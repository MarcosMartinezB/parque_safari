import json
import re
from datetime import timedelta
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache
from django.http import JsonResponse
from django.utils import timezone
from django.contrib import messages
from django.db import transaction

from usuarios.decorators import rol_requerido
from .models import Mesa, AsignacionMesa
from catalogo.models import PuntoVenta, Producto, Menu, ItemMenu
from caja.models import Jornada
from cocina.models import Pedido
from ventas.models import Venta, DetalleVenta
from auditoria.models import RegistroAuditoria

ESTADOS_VENTA_SALON = ('REGISTRADA', 'ABIERTA', 'CUENTA_SOLICITADA')
PRIORIDAD_COCINA = {'PREPARADO': 4, 'EN_PREPARACION': 3, 'PENDIENTE': 2, 'ENTREGADO': 1}


def _obtener_pv_mesas(request, usar_usuario=False):
    """Obtiene el punto de venta para salón/gestión de mesas priorizando Restaurante Principal."""
    if usar_usuario and request.user.punto_venta:
        return request.user.punto_venta
    pv_id = request.GET.get('pv') or request.POST.get('pv_id')
    if pv_id and str(pv_id).isdigit():
        pv = PuntoVenta.objects.filter(id_punto_venta=int(pv_id), activo=True).first()
        if pv:
            return pv
    return (
        PuntoVenta.objects.filter(activo=True, nombre='Restaurante Principal').first()
        or PuntoVenta.objects.filter(activo=True).order_by('id_punto_venta').first()
    )


def _redirect_mesero_panel(request):
    """Redirige a mesero_panel preservando ?pv= si fue enviado en el formulario."""
    next_pv = request.POST.get('next_pv') or request.GET.get('pv')
    if next_pv and str(next_pv).isdigit():
        return redirect(f"{reverse('mesero_panel')}?pv={int(next_pv)}")
    return redirect('mesero_panel')


@login_required
@rol_requerido('Administrador', 'Mesero', 'Cajero')
@never_cache
def mesero_panel(request):
    """
    Panel operativo del salón para Meseros y Cajeros.
    - Mapa táctil de mesas habilitadas (A1 a H7) con soporte de unificación y tiempo de permanencia.
    - Despacho de pedidos listos.
    - Reasignación de mesas.
    """
    pv = _obtener_pv_mesas(request, usar_usuario=True)
    puntos_venta = PuntoVenta.objects.filter(activo=True).order_by('id_punto_venta')

    mesas_db = (
        Mesa.objects.filter(punto_venta=pv, activa=True)
        .select_related('mesa_principal')
        .prefetch_related('mesas_unidas', 'asignaciones__venta')
        .order_by('numero_mesa')
        if pv else []
    )
    mesas_info = []

    ahora = timezone.now()
    venta_ids = []
    asigs_temp = []
    for m in mesas_db:
        asig = m.asignacion_vigente
        asigs_temp.append((m, asig))
        if asig and asig.venta_id:
            venta_ids.append(asig.venta_id)

    pedidos_por_venta = {}
    ventas_dict = {}
    if venta_ids:
        venta_ids_set = set(venta_ids)
        for p_row in Pedido.objects.filter(venta_id__in=venta_ids_set).exclude(estado='CANCELADO').values('venta_id', 'estado'):
            vid = p_row['venta_id']
            actual = pedidos_por_venta.get(vid)
            if not actual or PRIORIDAD_COCINA.get(p_row['estado'], 0) > PRIORIDAD_COCINA.get(actual, 0):
                pedidos_por_venta[vid] = p_row['estado']

        for v in (
            Venta.objects.filter(id_venta__in=venta_ids_set)
            .select_related('mesero')
            .prefetch_related('detalles__producto', 'pedidos__detalles_cocina__producto')
        ):
            ventas_dict[v.id_venta] = v

    cuentas_salon_dict = {}
    mesas_libres_count = 0
    mesas_ocupadas_count = 0
    mesas_unidas_count = 0
    for m, asig in asigs_temp:
        minutos_ocupada = 0
        estado_pedido = None
        venta_obj = None
        if asig:
            minutos_ocupada = int((ahora - asig.fecha_asignacion).total_seconds() // 60)
            estado_pedido = pedidos_por_venta.get(asig.venta_id)
            venta_obj = ventas_dict.get(asig.venta_id)
            mesas_ocupadas_count += 1
            if venta_obj and str(venta_obj.id_venta) not in cuentas_salon_dict:
                detalles_ser = [
                    {
                        'id_detalle': d.id_detalle_venta,
                        'nombre': d.producto.nombre,
                        'cantidad': d.cantidad,
                        'precio': int(d.precio_aplicado),
                        'subtotal': int(d.subtotal),
                        'observacion': d.observacion or '',
                        'anulado': bool(d.anulado),
                        'tipo': d.producto.tipo_producto,
                    }
                    for d in venta_obj.detalles.all()
                ]
                pedidos_ser = [
                    {
                        'id_pedido': ped.id_pedido,
                        'estado': ped.estado,
                        'estado_label': ped.get_estado_display(),
                        'es_adicion': ped.es_adicion,
                        'hora': timezone.localtime(ped.fecha_registro).strftime('%H:%M:%S'),
                        'puede_cancelar': (
                            ped.estado in ('PENDIENTE', 'EN_PREPARACION')
                            and venta_obj.estado in ('ABIERTA', 'CUENTA_SOLICITADA')
                        ),
                        'items': [
                            {'nombre': d.producto.nombre, 'cantidad': d.cantidad, 'observacion': d.observacion or ''}
                            for d in ped.items_cocina
                        ],
                    }
                    for ped in venta_obj.pedidos.all().order_by('fecha_registro')
                ]
                cuentas_salon_dict[str(venta_obj.id_venta)] = {
                    'id_venta': venta_obj.id_venta,
                    'mesa': m.mesa_raiz.codigo_grupo,
                    'mesa_id': m.mesa_raiz.id_mesa,
                    'estado': venta_obj.estado,
                    'estado_label': venta_obj.get_estado_display(),
                    'total': int(venta_obj.total),
                    'mesero': venta_obj.mesero.nombre_completo if venta_obj.mesero else 'Caja / POS',
                    'es_pagada': venta_obj.estado == 'REGISTRADA',
                    'detalles': detalles_ser,
                    'pedidos': pedidos_ser,
                }
        else:
            mesas_libres_count += 1
        if m.es_secundaria or m.tiene_unidas:
            mesas_unidas_count += 1

        mesas_info.append({
            'mesa': m,
            'ocupada': asig is not None,
            'asignacion': asig,
            'fecha_asignacion_iso': asig.fecha_asignacion.isoformat() if asig else '',
            'minutos_ocupada': minutos_ocupada,
            'estado_pedido': estado_pedido,
            'venta': venta_obj,
            'es_secundaria': m.es_secundaria,
            'mesa_principal': m.mesa_principal,
            'tiene_unidas': m.tiene_unidas,
            'codigo_grupo': m.codigo_grupo,
            'capacidad_total': m.capacidad_total,
            'cantidad_unidas': m.mesas_unidas.filter(activa=True).count(),
        })

    # Productos activos del menú del local para tomar pedidos desde salón
    menu_pv = Menu.objects.filter(punto_venta=pv, activo=True).first() if pv else None
    if menu_pv:
        items_menu = ItemMenu.objects.select_related('producto').filter(
            menu=menu_pv, activo=True, producto__activo=True
        ).order_by('orden', 'producto__nombre')
        productos_salon = [it.producto for it in items_menu]
    else:
        productos_salon = []

    jornada_abierta = Jornada.objects.filter(punto_venta=pv, estado='ABIERTA').first() if pv else None

    # Mesas disponibles individuales para reasignación (ni ocupadas, ni unidas a otra)
    mesas_libres = (
        Mesa.objects.filter(punto_venta=pv, activa=True, mesa_principal__isnull=True)
        .exclude(asignaciones__estado='ACTIVA')
        .exclude(mesas_unidas__activa=True)
        .distinct()
        .order_by('numero_mesa')
        if pv else []
    )

    # Mesas que pueden encabezar una unificación (libres u ocupadas, pero no secundarias)
    mesas_principales_candidatas = (
        Mesa.objects.filter(punto_venta=pv, activa=True, mesa_principal__isnull=True)
        .order_by('numero_mesa')
        if pv else []
    )

    # Pedidos preparados en cocina listos para despacho en salón
    pedidos_listos = Pedido.objects.filter(
        estado='PREPARADO', venta__estado__in=ESTADOS_VENTA_SALON
    ).select_related(
        'venta__punto_venta', 'venta__caja__punto_venta'
    ).prefetch_related(
        'venta__detalles__producto',
        'detalles_cocina__producto',
        'venta__asignaciones_mesa__mesa__mesas_unidas',
        'venta__asignaciones_mesa__mesa__mesa_principal',
    ).order_by('fecha_preparado')

    # Pedidos actualmente en preparación en cocina
    pedidos_preparando = Pedido.objects.filter(
        estado='EN_PREPARACION', venta__estado__in=ESTADOS_VENTA_SALON
    ).select_related(
        'venta__punto_venta', 'venta__caja__punto_venta'
    ).prefetch_related(
        'venta__detalles__producto',
        'detalles_cocina__producto',
        'venta__asignaciones_mesa__mesa__mesas_unidas',
        'venta__asignaciones_mesa__mesa__mesa_principal',
    ).order_by('fecha_registro')

    pedidos_pendientes_ids = list(
        Pedido.objects.filter(estado='PENDIENTE', venta__estado__in=ESTADOS_VENTA_SALON)
        .values_list('id_pedido', flat=True)
        .order_by('id_pedido')
    )

    return render(request, 'mesas/panel_mesero.html', {
        'punto_venta': pv,
        'puntos_venta': puntos_venta,
        'jornada_abierta': jornada_abierta,
        'productos_salon': productos_salon,
        'salon_tiene_cocina': any(p.tipo_producto == 'ELABORACION_PROPIA' for p in productos_salon),
        'salon_tiene_terminados': any(p.tipo_producto == 'TERMINADO' for p in productos_salon),
        'salon_tiene_tickets': any(p.tipo_producto == 'TICKET_ACTIVIDAD' for p in productos_salon),
        'mesas_info': mesas_info,
        'total_mesas': len(mesas_info),
        'mesas_libres_count': mesas_libres_count,
        'mesas_ocupadas_count': mesas_ocupadas_count,
        'mesas_unidas_count': mesas_unidas_count,
        'mesas_libres': mesas_libres,
        'mesas_principales_candidatas': mesas_principales_candidatas,
        'pedidos_listos': pedidos_listos,
        'pedidos_preparando': pedidos_preparando,
        'pedidos_pendientes_ids': pedidos_pendientes_ids,
        'cuentas_salon_dict': cuentas_salon_dict,
    })


@login_required
@rol_requerido('Administrador', 'Mesero', 'Cajero')
@never_cache
def api_salon_estado(request):
    """API ligera para sincronización automática en vivo del Salón cada 5 segundos."""
    pv = _obtener_pv_mesas(request, usar_usuario=True)

    pedidos_listos = Pedido.objects.filter(
        estado='PREPARADO', venta__estado__in=ESTADOS_VENTA_SALON
    ).prefetch_related(
        'venta__asignaciones_mesa__mesa__mesas_unidas',
        'venta__asignaciones_mesa__mesa__mesa_principal',
    ).order_by('fecha_preparado')

    listos_data = []
    for p in pedidos_listos:
        asig = p.venta.asignaciones_mesa.filter(estado='ACTIVA').first()
        destino = f"MESA {asig.mesa.codigo_grupo}" if asig else "Retiro en Barra"
        listos_data.append({
            'id_pedido': p.id_pedido,
            'mesa': destino,
        })

    pedidos_preparando = Pedido.objects.filter(
        estado='EN_PREPARACION', venta__estado__in=ESTADOS_VENTA_SALON
    ).prefetch_related(
        'venta__asignaciones_mesa__mesa__mesas_unidas',
        'venta__asignaciones_mesa__mesa__mesa_principal',
    ).order_by('fecha_registro')

    preparando_data = []
    for p in pedidos_preparando:
        asig = p.venta.asignaciones_mesa.filter(estado='ACTIVA').first()
        destino = f"MESA {asig.mesa.codigo_grupo}" if asig else "Retiro en Barra"
        preparando_data.append({
            'id_pedido': p.id_pedido,
            'mesa': destino,
        })

    pendientes_ids = list(
        Pedido.objects.filter(estado='PENDIENTE', venta__estado__in=ESTADOS_VENTA_SALON)
        .values_list('id_pedido', flat=True)
        .order_by('id_pedido')
    )

    ocupadas_ids = []
    unidas_pairs = []
    cuentas_sig = []
    if pv:
        mesas_pv = (
            Mesa.objects.filter(punto_venta=pv, activa=True)
            .select_related('mesa_principal')
            .prefetch_related('asignaciones__venta')
            .order_by('id_mesa')
        )
        for m in mesas_pv:
            asig = m.asignacion_vigente
            if asig:
                ocupadas_ids.append(m.id_mesa)
                if not m.es_secundaria and asig.venta_id:
                    cuentas_sig.append(f"{asig.venta_id}:{asig.venta.estado}:{int(asig.venta.total)}")
            if m.mesa_principal_id:
                unidas_pairs.append(f"{m.id_mesa}:{m.mesa_principal_id}")

    hace_2h = timezone.now() - timedelta(hours=2)
    anuladas_qs = Venta.objects.filter(
        estado='ANULADA', fecha_hora__gte=hace_2h
    ).prefetch_related('asignaciones_mesa__mesa').order_by('-id_venta')[:20]
    anuladas_recientes = []
    for v in anuladas_qs:
        asig = v.asignaciones_mesa.order_by('-fecha_asignacion').first()
        anuladas_recientes.append({
            'id_venta': v.id_venta,
            'mesa': f"Mesa {asig.mesa.numero_mesa}" if asig else "Sin mesa",
            'motivo': v.motivo_incidencia or 'Anulada por Administración',
        })

    return JsonResponse({
        'pedidos_listos': listos_data,
        'pedidos_preparando': preparando_data,
        'pendientes_ids': pendientes_ids,
        'ocupadas_ids': sorted(ocupadas_ids),
        'unidas_sig': ','.join(unidas_pairs),
        'cuentas_sig': cuentas_sig,
        'anuladas_recientes': anuladas_recientes,
    })


class _ProductoInactivoSalonError(Exception):
    def __init__(self, producto_id, producto_nombre):
        self.producto_id = producto_id
        self.producto_nombre = producto_nombre
        super().__init__(
            f'El producto "{producto_nombre}" fue desactivado por Administración y ya no está disponible.'
        )


@login_required
@rol_requerido('Administrador', 'Mesero', 'Cajero')
@require_POST
def tomar_pedido_mesa(request):
    """
    Permite al Mesero tomar un pedido inicial en mesa o agregar extras a una cuenta abierta.
    Crea o actualiza la Venta (ABIERTA) y genera comanda nueva o de adición en Cocina.
    """
    try:
        data = json.loads(request.body)
    except Exception:
        return JsonResponse({'status': 'error', 'message': 'Datos JSON inválidos.'}, status=400)

    mesa_id = data.get('mesa_id')
    items = data.get('items') or []
    if not mesa_id or not str(mesa_id).isdigit():
        return JsonResponse({'status': 'error', 'message': 'Debe seleccionar una mesa válida.'}, status=400)
    if not items:
        return JsonResponse({'status': 'error', 'message': 'Debe agregar al menos un producto a la orden.'}, status=400)

    try:
        with transaction.atomic():
            mesa = Mesa.objects.select_for_update().get(id_mesa=int(mesa_id), activa=True)
            mesa_raiz = mesa.mesa_raiz
            pv = mesa_raiz.punto_venta

            if not Jornada.objects.filter(punto_venta=pv, estado='ABIERTA').exists():
                raise ValueError(f"La jornada diaria de '{pv.nombre}' está cerrada. El Cajero debe iniciar la jornada primero.")

            menu_pv = Menu.objects.filter(punto_venta=pv, activo=True).first()
            asig_activa = mesa_raiz.asignaciones.filter(estado='ACTIVA').select_related('venta').first()

            es_adicion = False
            if asig_activa:
                venta = Venta.objects.select_for_update().get(id_venta=asig_activa.venta_id)
                if venta.estado not in ('ABIERTA', 'CUENTA_SOLICITADA'):
                    raise ValueError(
                        f"La Mesa {mesa_raiz.codigo_grupo} ya tiene una venta pagada (#{venta.id_venta}). Libérela cuando los clientes se retiren o tome un nuevo pedido luego."
                    )
                es_adicion = True
                if venta.estado == 'CUENTA_SOLICITADA':
                    venta.estado = 'ABIERTA'
                    venta.save(update_fields=['estado'])
            else:
                venta = Venta.objects.create(
                    caja=None,
                    punto_venta=pv,
                    mesero=request.user,
                    medio_pago='PENDIENTE',
                    modalidad_atencion='CON_MESA',
                    total=Decimal('0.00'),
                    estado='ABIERTA',
                )
                AsignacionMesa.objects.create(mesa=mesa_raiz, venta=venta, estado='ACTIVA')

            detalles_cocina_objs = []
            monto_agregado = Decimal('0.00')

            for it in items:
                prod_id = it.get('producto_id')
                cantidad = int(it.get('cantidad', 1))
                observacion = str(it.get('observacion', '')).strip()
                if cantidad <= 0 or cantidad > 999:
                    raise ValueError('La cantidad de cada producto debe estar entre 1 y 999.')
                if len(observacion) > 180:
                    raise ValueError('La observación no puede superar 180 caracteres.')

                prod = Producto.objects.select_for_update().filter(id_producto=prod_id).first()
                en_menu = bool(
                    menu_pv and prod and ItemMenu.objects.filter(menu=menu_pv, producto=prod, activo=True).exists()
                )
                if not prod or not prod.activo or not en_menu:
                    raise _ProductoInactivoSalonError(int(prod_id), prod.nombre if prod else f"#{prod_id}")

                if prod.tipo_producto != 'ELABORACION_PROPIA':
                    observacion = ''

                det = DetalleVenta.objects.create(
                    venta=venta,
                    producto=prod,
                    cantidad=cantidad,
                    precio_original=prod.precio,
                    precio_aplicado=prod.precio,
                    subtotal=prod.precio * cantidad,
                    observacion=observacion or None,
                )
                monto_agregado += det.subtotal
                if prod.tipo_producto == 'ELABORACION_PROPIA':
                    detalles_cocina_objs.append(det)

            total_actualizado = sum(
                d.subtotal for d in venta.detalles.filter(anulado=False)
            )
            venta.total = total_actualizado
            venta.save(update_fields=['total'])

            pedido_creado = None
            if detalles_cocina_objs:
                pedido_creado = Pedido.objects.create(
                    venta=venta,
                    estado='PENDIENTE',
                    es_adicion=es_adicion,
                )
                DetalleVenta.objects.filter(
                    id_detalle_venta__in=[d.id_detalle_venta for d in detalles_cocina_objs]
                ).update(pedido=pedido_creado)

            RegistroAuditoria.objects.create(
                usuario=request.user,
                tabla_afectada='venta',
                id_registro_afectado=venta.id_venta,
                accion='AGREGAR_EXTRAS_MESA' if es_adicion else 'CREAR_ORDEN_MESERO',
                datos_nuevos={
                    'mesa': mesa_raiz.codigo_grupo,
                    'monto_agregado': str(monto_agregado),
                    'total_cuenta': str(total_actualizado),
                    'pedido_cocina_id': pedido_creado.id_pedido if pedido_creado else None,
                    'es_adicion': es_adicion,
                },
            )

        msg = (
            f"Extras agregados a Mesa {mesa_raiz.codigo_grupo} (+${int(monto_agregado):,})."
            if es_adicion
            else f"Orden enviada en Mesa {mesa_raiz.codigo_grupo} (${int(total_actualizado):,})."
        )
        if pedido_creado:
            msg += f" Comanda #{pedido_creado.id_pedido} enviada a Cocina."
        return JsonResponse({'status': 'success', 'venta_id': venta.id_venta, 'message': msg})

    except _ProductoInactivoSalonError as err:
        return JsonResponse({
            'status': 'error',
            'code': 'PRODUCTO_INACTIVO',
            'producto_id': err.producto_id,
            'producto_nombre': err.producto_nombre,
            'message': str(err),
        }, status=400)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


@login_required
@rol_requerido('Administrador', 'Mesero', 'Cajero')
@require_POST
def solicitar_cuenta_mesa(request, venta_id):
    """Marca una cuenta abierta en mesa como CUENTA_SOLICITADA para avisar al Cajero en vivo."""
    venta = get_object_or_404(Venta, id_venta=venta_id)
    if venta.estado == 'CUENTA_SOLICITADA':
        messages.info(request, f"La cuenta #{venta.id_venta} ya fue solicitada a Caja.")
        return _redirect_mesero_panel(request)
    if venta.estado != 'ABIERTA':
        messages.warning(request, f"No se puede solicitar cuenta para una venta en estado {venta.get_estado_display()}.")
        return _redirect_mesero_panel(request)

    asig = venta.asignaciones_mesa.filter(estado='ACTIVA').select_related('mesa').first()
    mesa_txt = asig.mesa.codigo_grupo if asig else 'Sin mesa'

    venta.estado = 'CUENTA_SOLICITADA'
    venta.save(update_fields=['estado'])

    RegistroAuditoria.objects.create(
        usuario=request.user,
        tabla_afectada='venta',
        id_registro_afectado=venta.id_venta,
        accion='SOLICITAR_CUENTA',
        datos_nuevos={'mesa': mesa_txt, 'total': str(venta.total)},
    )
    messages.success(request, f"Cuenta de Mesa {mesa_txt} (${int(venta.total):,}) enviada a Caja para cobro.")
    return _redirect_mesero_panel(request)


@login_required
@rol_requerido('Administrador', 'Mesero', 'Cajero')
@require_POST
def cancelar_pedido_cocina(request, pedido_id):
    """
    Cancela una comanda de cocina en curso (PENDIENTE o EN_PREPARACION) con motivo obligatorio.
    Descuenta los platos cancelados de la cuenta abierta y alerta en vivo a Cocina.
    """
    pedido = get_object_or_404(Pedido.objects.select_related('venta'), id_pedido=pedido_id)
    motivo = request.POST.get('motivo', '').strip()

    if len(motivo) < 5 or len(motivo) > 180:
        messages.error(request, 'El motivo de cancelación debe tener entre 5 y 180 caracteres.')
        return _redirect_mesero_panel(request)

    if pedido.estado not in ('PENDIENTE', 'EN_PREPARACION'):
        messages.warning(request, f"La comanda #{pedido.id_pedido} ya está en estado '{pedido.get_estado_display()}' y no puede cancelarse aquí.")
        return _redirect_mesero_panel(request)

    if pedido.venta.estado == 'REGISTRADA' and not request.user.tiene_rol('Administrador'):
        messages.error(request, 'La venta ya fue cobrada; solicite al Administrador la anulación desde su panel.')
        return _redirect_mesero_panel(request)

    with transaction.atomic():
        estado_prev = pedido.estado
        pedido.estado = 'CANCELADO'
        pedido.motivo_cancelacion = motivo
        pedido.save(update_fields=['estado', 'motivo_cancelacion'])

        detalles_p = pedido.detalles_cocina.filter(anulado=False)
        if detalles_p.exists():
            detalles_p.update(anulado=True)
        else:
            pedido.venta.detalles.filter(anulado=False, producto__tipo_producto='ELABORACION_PROPIA').update(anulado=True)

        venta = pedido.venta
        nuevo_total = sum(d.subtotal for d in venta.detalles.filter(anulado=False))
        venta.total = nuevo_total
        update_fields_v = ['total']

        # Si ya no quedan ítems vigentes en una cuenta no cobrada, cerrar venta y liberar mesa
        if not venta.detalles.filter(anulado=False).exists() and venta.estado in ('ABIERTA', 'CUENTA_SOLICITADA'):
            venta.estado = 'ANULADA'
            venta.motivo_incidencia = f"Cancelación total: {motivo}"[:200]
            update_fields_v.extend(['estado', 'motivo_incidencia'])
            asig = venta.asignaciones_mesa.filter(estado='ACTIVA').select_related('mesa').first()
            if asig:
                asig.estado = 'LIBERADA'
                asig.fecha_liberacion = timezone.now()
                asig.save()
                asig.mesa.mesas_unidas.update(mesa_principal=None)

        venta.save(update_fields=update_fields_v)

        RegistroAuditoria.objects.create(
            usuario=request.user,
            tabla_afectada='pedido',
            id_registro_afectado=pedido.id_pedido,
            accion='CANCELAR_PEDIDO_COCINA',
            datos_anteriores={'estado': estado_prev},
            datos_nuevos={
                'estado': 'CANCELADO',
                'motivo': motivo,
                'estaba_en_preparacion': estado_prev == 'EN_PREPARACION',
                'nuevo_total_venta': str(nuevo_total),
            },
        )

    messages.warning(request, f"Comanda #{pedido.id_pedido} cancelada. Cocina ya recibió la alerta.")
    return _redirect_mesero_panel(request)


@login_required
@rol_requerido('Administrador', 'Mesero', 'Cajero')
@require_POST
def registrar_fuga_mesa(request, venta_id):
    """
    Registra un retiro sin pago (FUGA) sobre una cuenta abierta o solicitada en mesa.
    No afecta el efectivo en caja, cancela comandas pendientes, libera la mesa y deja trazabilidad auditable.
    """
    venta = get_object_or_404(Venta, id_venta=venta_id)
    motivo = request.POST.get('motivo', '').strip()

    if len(motivo) < 5 or len(motivo) > 180:
        messages.error(request, 'Debe ingresar una descripción del incidente entre 5 y 180 caracteres.')
        return _redirect_mesero_panel(request)

    if venta.estado not in ('ABIERTA', 'CUENTA_SOLICITADA'):
        messages.warning(request, f"Solo se puede registrar retiro sin pago en cuentas impagas (estado actual: {venta.get_estado_display()}).")
        return _redirect_mesero_panel(request)

    with transaction.atomic():
        venta.estado = 'FUGA'
        venta.motivo_incidencia = motivo
        venta.save(update_fields=['estado', 'motivo_incidencia'])

        venta.pedidos.filter(estado__in=['PENDIENTE', 'EN_PREPARACION', 'PREPARADO']).update(
            estado='CANCELADO',
            motivo_cancelacion=f"Retiro sin pago (Fuga): {motivo}"[:200],
        )

        asig = venta.asignaciones_mesa.filter(estado='ACTIVA').select_related('mesa').first()
        mesa_txt = None
        if asig:
            mesa_txt = asig.mesa.codigo_grupo
            asig.estado = 'LIBERADA'
            asig.fecha_liberacion = timezone.now()
            asig.save()
            asig.mesa.mesas_unidas.update(mesa_principal=None)

        RegistroAuditoria.objects.create(
            usuario=request.user,
            tabla_afectada='venta',
            id_registro_afectado=venta.id_venta,
            accion='REGISTRAR_FUGA_MESA',
            datos_nuevos={
                'estado': 'FUGA',
                'mesa': mesa_txt,
                'monto_perdido': str(venta.total),
                'motivo': motivo,
            },
        )

    messages.error(request, f"Incidencia registrada: Venta #{venta.id_venta} cerrada como Retiro sin Pago (Mesa {mesa_txt or '-'} liberada).")
    return _redirect_mesero_panel(request)


@login_required
@rol_requerido('Administrador', 'Mesero', 'Cajero')
@require_POST
def unificar_mesas(request):
    """Unifica una o más mesas libres a una mesa principal para atender grupos grandes."""
    mesa_principal_id = request.POST.get('mesa_principal_id')
    sec_raw = request.POST.getlist('mesas_secundarias')

    if not mesa_principal_id or not str(mesa_principal_id).isdigit():
        messages.error(request, 'Debe seleccionar una mesa principal válida.')
        return _redirect_mesero_panel(request)

    principal = get_object_or_404(Mesa, id_mesa=int(mesa_principal_id), activa=True)

    sec_ids = []
    vistos = {principal.id_mesa}
    for raw_id in sec_raw:
        if str(raw_id).isdigit():
            val = int(raw_id)
            if val not in vistos:
                vistos.add(val)
                sec_ids.append(val)

    if not sec_ids:
        messages.error(request, 'Debe seleccionar al menos una mesa adicional libre para unificar.')
        return _redirect_mesero_panel(request)

    try:
        with transaction.atomic():
            principal = Mesa.objects.select_for_update().get(id_mesa=principal.id_mesa, activa=True)
            if principal.es_secundaria:
                raise ValueError(
                    f"La Mesa {principal.numero_mesa} ya está unida a la Mesa {principal.mesa_principal.numero_mesa}."
                )

            secundarias = list(
                Mesa.objects.select_for_update()
                .filter(id_mesa__in=sec_ids, punto_venta=principal.punto_venta, activa=True)
                .order_by('numero_mesa')
            )
            if len(secundarias) != len(sec_ids):
                raise ValueError('Una o más mesas seleccionadas no están activas o pertenecen a otro local.')

            for s in secundarias:
                if s.esta_ocupada:
                    raise ValueError(f"La Mesa {s.numero_mesa} está ocupada y no puede unirse como mesa adicional.")
                if s.es_secundaria:
                    raise ValueError(f"La Mesa {s.numero_mesa} ya pertenece a otro grupo de mesas.")
                if s.tiene_unidas:
                    raise ValueError(f"La Mesa {s.numero_mesa} ya encabeza otro grupo de mesas.")

            if len(principal.grupo_mesas) + len(secundarias) > 6:
                raise ValueError('Se pueden unificar como máximo 6 mesas en un mismo grupo.')

            for s in secundarias:
                s.mesa_principal = principal
                s.save(update_fields=['mesa_principal'])

            RegistroAuditoria.objects.create(
                usuario=request.user,
                tabla_afectada='mesa',
                id_registro_afectado=principal.id_mesa,
                accion='UNIFICAR_MESAS',
                datos_nuevos={
                    'grupo': principal.codigo_grupo,
                    'capacidad_total': principal.capacidad_total,
                }
            )
        messages.success(
            request,
            f"Mesas unificadas exitosamente: {principal.codigo_grupo} (Capacidad total: {principal.capacidad_total} personas)."
        )
    except ValueError as err:
        messages.error(request, str(err))

    return _redirect_mesero_panel(request)


@login_required
@rol_requerido('Administrador', 'Mesero', 'Cajero')
@require_POST
def separar_mesas(request, mesa_id):
    """Separa una mesa secundaria o disuelve un grupo completo de mesas unificadas."""
    mesa = get_object_or_404(Mesa, id_mesa=mesa_id)

    with transaction.atomic():
        if mesa.es_secundaria:
            principal_cod = mesa.mesa_principal.numero_mesa
            mesa.mesa_principal = None
            mesa.save(update_fields=['mesa_principal'])
            RegistroAuditoria.objects.create(
                usuario=request.user,
                tabla_afectada='mesa',
                id_registro_afectado=mesa.id_mesa,
                accion='SEPARAR_MESAS',
                datos_nuevos={'mesa_separada': mesa.numero_mesa, 'mesa_principal': principal_cod}
            )
            messages.success(request, f"Mesa {mesa.numero_mesa} separada de Mesa {principal_cod}.")
        elif mesa.mesas_unidas.exists():
            unidas = list(mesa.mesas_unidas.values_list('numero_mesa', flat=True))
            mesa.mesas_unidas.update(mesa_principal=None)
            RegistroAuditoria.objects.create(
                usuario=request.user,
                tabla_afectada='mesa',
                id_registro_afectado=mesa.id_mesa,
                accion='SEPARAR_MESAS',
                datos_nuevos={'mesa_principal': mesa.numero_mesa, 'mesas_liberadas': unidas}
            )
            messages.success(request, f"Grupo de Mesa {mesa.numero_mesa} separado ({', '.join(unidas)} disponibles individualmente).")
        else:
            messages.info(request, f"La Mesa {mesa.numero_mesa} no tiene mesas unificadas.")

    return _redirect_mesero_panel(request)


@login_required
@rol_requerido('Administrador', 'Mesero', 'Cajero')
@require_POST
def reasignar_mesa(request):
    """Traslada una venta o pedido desde una mesa hacia otra cuando el cliente solicita un cambio."""
    asignacion_id = request.POST.get('asignacion_id')
    nueva_mesa_id = request.POST.get('nueva_mesa_id')

    asig_actual = get_object_or_404(AsignacionMesa, id_asignacion=asignacion_id, estado='ACTIVA')
    nueva_mesa = get_object_or_404(Mesa, id_mesa=nueva_mesa_id, activa=True)

    if nueva_mesa.es_secundaria:
        messages.error(request, f"La Mesa {nueva_mesa.numero_mesa} está unida a la Mesa {nueva_mesa.mesa_principal.numero_mesa}. Sepárela o elija la mesa principal.")
        return _redirect_mesero_panel(request)

    if nueva_mesa.esta_ocupada:
        messages.error(request, f"La Mesa {nueva_mesa.numero_mesa} ya está ocupada. Seleccione una mesa libre.")
        return _redirect_mesero_panel(request)

    with transaction.atomic():
        mesa_origen = asig_actual.mesa
        mesa_origen_nombre = mesa_origen.codigo_grupo
        asig_actual.estado = 'LIBERADA'
        asig_actual.fecha_liberacion = timezone.now()
        asig_actual.save()
        mesa_origen.mesas_unidas.update(mesa_principal=None)

        nueva_asig = AsignacionMesa.objects.create(
            mesa=nueva_mesa,
            venta=asig_actual.venta,
            estado='ACTIVA'
        )

        RegistroAuditoria.objects.create(
            usuario=request.user,
            tabla_afectada='asignacion_mesa',
            id_registro_afectado=nueva_asig.id_asignacion,
            accion='REASIGNAR_MESA',
            datos_nuevos={
                'venta_id': asig_actual.venta_id,
                'mesa_origen': mesa_origen_nombre,
                'mesa_destino': nueva_mesa.numero_mesa
            }
        )

    messages.success(request, f"Pedido trasladado exitosamente desde Mesa {mesa_origen_nombre} a Mesa {nueva_mesa.numero_mesa}.")
    return _redirect_mesero_panel(request)


@login_required
@rol_requerido('Administrador', 'Mesero', 'Cajero')
@require_POST
def liberar_mesa_manual(request, mesa_id):
    """Liberación manual de una mesa (o grupo de mesas unificadas) que fue desocupada por los clientes."""
    mesa = get_object_or_404(Mesa, id_mesa=mesa_id)
    mesa_raiz = mesa.mesa_raiz
    asig = mesa_raiz.asignacion_vigente

    if asig:
        if asig.venta.estado in ('ABIERTA', 'CUENTA_SOLICITADA'):
            messages.warning(
                request,
                f"La Mesa {mesa_raiz.codigo_grupo} tiene una cuenta impaga (#{asig.venta_id} por ${int(asig.venta.total):,}). "
                "Solicite la cuenta para cobrar en Caja o registre Retiro sin Pago desde 'Ver Cuenta'."
            )
            return _redirect_mesero_panel(request)
        with transaction.atomic():
            codigo_grupo = mesa_raiz.codigo_grupo
            asig.estado = 'LIBERADA'
            asig.fecha_liberacion = timezone.now()
            asig.save()
            mesa_raiz.mesas_unidas.update(mesa_principal=None)

            RegistroAuditoria.objects.create(
                usuario=request.user,
                tabla_afectada='asignacion_mesa',
                id_registro_afectado=asig.id_asignacion,
                accion='LIBERAR_MESA_MANUAL',
                datos_nuevos={'mesa': codigo_grupo, 'venta_id': asig.venta_id}
            )
        messages.success(request, f"Mesa {codigo_grupo} liberada y disponible para nueva asignación.")
    else:
        messages.info(request, f"La Mesa {mesa.numero_mesa} ya se encuentra libre.")

    return _redirect_mesero_panel(request)


@login_required
@rol_requerido('Administrador', 'Mesero', 'Cajero')
@require_POST
def marcar_entregado(request, pedido_id):
    """Registra la entrega física del pedido al cliente sin liberar automáticamente la mesa (se libera al retirarse)."""
    pedido = get_object_or_404(Pedido, id_pedido=pedido_id)

    if pedido.estado in ('PENDIENTE', 'EN_PREPARACION'):
        messages.error(request, 'No se puede entregar un pedido que aún está pendiente o en preparación en cocina.')
        return _redirect_mesero_panel(request)

    if pedido.estado == 'ENTREGADO':
        messages.info(request, f"El pedido #{pedido.id_pedido} ya fue entregado previamente.")
        return _redirect_mesero_panel(request)

    with transaction.atomic():
        pedido.estado = 'ENTREGADO'
        pedido.fecha_entrega = timezone.now()
        pedido.save()

        minutos_espera = int((pedido.fecha_entrega - pedido.fecha_registro).total_seconds() // 60)

        asig = pedido.venta.asignaciones_mesa.filter(estado='ACTIVA').first()
        mesa_entrega = asig.mesa.codigo_grupo if asig else None

        RegistroAuditoria.objects.create(
            usuario=request.user,
            tabla_afectada='pedido',
            id_registro_afectado=pedido.id_pedido,
            accion='ENTREGA_PEDIDO',
            datos_nuevos={
                'estado': 'ENTREGADO',
                'minutos_espera_total': minutos_espera,
                'mesa_entrega': mesa_entrega,
                'mesa_sigue_ocupada': asig is not None,
                'fecha_entrega': str(pedido.fecha_entrega)
            }
        )

    if mesa_entrega:
        msg = (
            f"¡Pedido #{pedido.id_pedido} entregado en Mesa {mesa_entrega}! "
            f"(Tiempo de atención: {minutos_espera} min). "
            "La mesa sigue ocupada hasta que los clientes se retiren y la libere manualmente."
        )
    else:
        msg = f"¡Pedido #{pedido.id_pedido} ENTREGADO! (Tiempo total de atención: {minutos_espera} min)."
    messages.success(request, msg)

    return _redirect_mesero_panel(request)


@login_required
@rol_requerido('Administrador')
@never_cache
def gestion_mesas(request):
    """Mantenedor para crear, habilitar y administrar mesas (A1 a H7)."""
    puntos_venta = PuntoVenta.objects.filter(activo=True).order_by('id_punto_venta')
    pv = _obtener_pv_mesas(request, usar_usuario=False)

    if request.method == 'POST' and pv:
        action = request.POST.get('action')

        if action == 'toggle_serie':
            serie = request.POST.get('serie', '').strip().upper()
            if serie in ('A', 'B', 'C', 'D', 'E', 'F', 'G', 'H'):
                habilitar = request.POST.get('habilitar') == '1'
                qs = Mesa.objects.filter(punto_venta=pv, numero_mesa__startswith=serie)
                if not habilitar:
                    Mesa.objects.filter(mesa_principal__in=qs).update(mesa_principal=None)
                    qs.update(activa=False, mesa_principal=None)
                else:
                    qs.update(activa=True)
                estado_txt = "habilitada para alta afluencia" if habilitar else "deshabilitada"
                messages.success(request, f"Serie {serie} completa {estado_txt} en {pv.nombre}.")

        elif action == 'toggle_mesa':
            mesa_id = request.POST.get('mesa_id')
            mesa = get_object_or_404(Mesa, id_mesa=mesa_id, punto_venta=pv)
            mesa.activa = not mesa.activa
            if not mesa.activa:
                Mesa.objects.filter(mesa_principal=mesa).update(mesa_principal=None)
                mesa.mesa_principal = None
            mesa.save()
            estado_txt = "habilitada" if mesa.activa else "deshabilitada"
            messages.success(request, f"Mesa {mesa.numero_mesa} {estado_txt}.")

        elif action == 'crear_mesa':
            numero = request.POST.get('numero_mesa', '').strip().upper()
            capacidad_raw = request.POST.get('capacidad', '4').strip()
            try:
                capacidad = int(capacidad_raw)
                if capacidad < 1 or capacidad > 20:
                    raise ValueError
            except ValueError:
                messages.error(request, 'La capacidad de la mesa debe ser un número entre 1 y 20 personas.')
                return redirect(f"{reverse('gestion_mesas')}?pv={pv.id_punto_venta}")

            if not re.match(r'^[A-H][1-7]$', numero):
                messages.error(request, 'El código de mesa debe pertenecer a las series A-H con número del 1 al 7 (Ej: A1, E7, F2, H7).')
            elif Mesa.objects.filter(punto_venta=pv, numero_mesa=numero).exists():
                messages.error(request, f"La mesa {numero} ya existe en {pv.nombre}.")
            else:
                Mesa.objects.create(punto_venta=pv, numero_mesa=numero, capacidad=capacidad, activa=True)
                messages.success(request, f"Mesa {numero} creada exitosamente en {pv.nombre}.")

        return redirect(f"{reverse('gestion_mesas')}?pv={pv.id_punto_venta}")

    # Agrupar mesas por serie (A, B, C, D, E, F, G, H)
    series = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
    mesas_por_serie = {}
    for s in series:
        mesas_s = Mesa.objects.filter(punto_venta=pv, numero_mesa__startswith=s).order_by('numero_mesa') if pv else Mesa.objects.none()
        activas_count = mesas_s.filter(activa=True).count()
        mesas_por_serie[s] = {
            'mesas': mesas_s,
            'total': mesas_s.count(),
            'activas': activas_count,
            'todas_activas': activas_count == mesas_s.count() and mesas_s.count() > 0,
        }

    return render(request, 'mesas/gestion_mesas.html', {
        'punto_venta': pv,
        'puntos_venta': puntos_venta,
        'mesas_por_serie': mesas_por_serie,
    })
