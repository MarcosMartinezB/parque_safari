import csv
import json
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache
from django.db import transaction
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.db.models import Sum, Count, Avg, F, Q

from usuarios.models import Usuario
from usuarios.decorators import rol_requerido
from caja.models import Jornada, Caja, MovimientoCaja
from catalogo.models import PuntoVenta, Producto, Menu, ItemMenu
from mesas.models import Mesa, AsignacionMesa
from cocina.models import Pedido
from comprobantes.models import Comprobante
from auditoria.models import RegistroAuditoria
from .models import Venta, DetalleVenta, Descuento

def _resolver_pv_pos(request):
    """Obtiene el punto de venta activo para el terminal POS."""
    user = request.user
    pv = user.punto_venta
    if not pv and user.tiene_rol('Administrador'):
        pv_id = request.GET.get('pv')
        if pv_id and str(pv_id).isdigit():
            pv = PuntoVenta.objects.filter(id_punto_venta=int(pv_id), activo=True).first()
        if not pv:
            pv = (
                PuntoVenta.objects.filter(activo=True, nombre='Restaurante Principal').first()
                or PuntoVenta.objects.filter(activo=True).order_by('id_punto_venta').first()
            )
    return pv


def _serializar_mesas_pv(pv):
    """Serializa las mesas activas de un local incluyendo estado de ocupación y unificación."""
    if not pv:
        return []
    mesas_db = (
        Mesa.objects.filter(punto_venta=pv, activa=True)
        .select_related('mesa_principal')
        .prefetch_related('mesas_unidas', 'asignaciones')
        .order_by('numero_mesa')
    )
    mesas = []
    for m in mesas_db:
        mesas.append({
            'id_mesa': m.id_mesa,
            'numero_mesa': m.numero_mesa,
            'capacidad': m.capacidad,
            'codigo_grupo': m.codigo_grupo,
            'capacidad_total': m.capacidad_total,
            'es_secundaria': m.es_secundaria,
            'mesa_principal_codigo': m.mesa_principal.numero_mesa if m.es_secundaria else '',
            'tiene_unidas': m.tiene_unidas,
            'ocupada': m.esta_ocupada,
        })
    return mesas


def _ultimas_ventas_con_comprobante(caja, limite=8):
    """Retorna las últimas ventas registradas de una caja junto con su boleta principal."""
    ventas = list(
        Venta.objects.filter(caja=caja, estado='REGISTRADA')
        .order_by('-fecha_hora')[:limite]
    )
    if not ventas:
        return []
    comps = Comprobante.objects.filter(
        venta__in=ventas, tipo_comprobante='BOLETA_INTERNA'
    ).values('venta_id', 'id_comprobante', 'folio')
    comp_map = {c['venta_id']: c for c in comps}
    res = []
    for v in ventas:
        c = comp_map.get(v.id_venta)
        res.append({
            'venta': v,
            'folio': c['folio'] if c else f"A{v.id_venta:05d}",
            'comprobante_id': c['id_comprobante'] if c else None,
        })
    return res


@login_required
@rol_requerido('Administrador', 'Cajero')
@never_cache
def pos_venta(request):
    """
    Terminal táctil de ventas Full HD (1920 × 1080 px).
    """
    user = request.user
    pv = _resolver_pv_pos(request)

    if not pv:
        messages.error(request, 'No tienes asignado un Punto de Venta activo.')
        return redirect('caja_panel')

    jornada = Jornada.objects.filter(punto_venta=pv, estado='ABIERTA').first()
    if not jornada:
        messages.warning(request, f"La jornada diaria de '{pv.nombre}' no está abierta. Inicie la jornada antes de vender.")
        return redirect('caja_panel')

    caja = Caja.objects.filter(jornada=jornada, usuario=user, estado='ABIERTA').first()
    if not caja:
        messages.warning(request, "Debes abrir tu caja individual antes de ingresar a la terminal de ventas.")
        return redirect('caja_panel')

    menu_pv = Menu.objects.filter(punto_venta=pv, activo=True).first()
    if menu_pv:
        items_menu = ItemMenu.objects.select_related('producto').filter(
            menu=menu_pv,
            activo=True,
            producto__activo=True
        ).order_by('orden', 'producto__nombre')
        productos = [item.producto for item in items_menu]
    else:
        productos = []

    mesas = _serializar_mesas_pv(pv)
    trabajadores = Usuario.objects.filter(activo=True).order_by('nombre_completo')
    ultimas_ventas_turno = _ultimas_ventas_con_comprobante(caja, limite=8)

    cuentas_pendientes = _serializar_cuentas_pv(pv)

    return render(request, 'ventas/pos_venta.html', {
        'punto_venta': pv,
        'jornada': jornada,
        'caja': caja,
        'productos': productos,
        'tiene_cocina': any(p.tipo_producto == 'ELABORACION_PROPIA' for p in productos),
        'tiene_terminados': any(p.tipo_producto == 'TERMINADO' for p in productos),
        'tiene_tickets': any(p.tipo_producto == 'TICKET_ACTIVIDAD' for p in productos),
        'mesas': mesas,
        'tiene_mesas': len(mesas) > 0,
        'trabajadores': trabajadores,
        'ultimas_ventas_turno': ultimas_ventas_turno,
        'cuentas_mesa_pendientes': cuentas_pendientes,
    })


class _ProductoInactivoError(Exception):
    def __init__(self, producto_id, producto_nombre):
        self.producto_id = producto_id
        self.producto_nombre = producto_nombre
        super().__init__(
            f'El producto "{producto_nombre}" fue desactivado por Administración y ya no está disponible para la venta.'
        )


def _serializar_catalogo_pv(pv):
    if not pv:
        return []
    menu_pv = Menu.objects.filter(punto_venta=pv, activo=True).first()
    if not menu_pv:
        return []
    items_menu = ItemMenu.objects.select_related('producto').filter(
        menu=menu_pv, activo=True, producto__activo=True
    ).order_by('orden', 'producto__nombre')
    return [
        {
            'id': item.producto.id_producto,
            'nombre': item.producto.nombre,
            'precio': int(item.producto.precio),
            'tipo': item.producto.tipo_producto,
        }
        for item in items_menu
    ]


def _serializar_cuentas_pv(pv):
    if not pv:
        return []
    ventas_abiertas = (
        Venta.objects.filter(punto_venta=pv, estado__in=['CUENTA_SOLICITADA', 'ABIERTA'])
        .select_related('mesero')
        .prefetch_related(
            'asignaciones_mesa__mesa__mesas_unidas',
            'asignaciones_mesa__mesa__mesa_principal',
            'detalles__producto',
        )
        .order_by('-estado', 'fecha_hora')
    )
    resultado = []
    for v in ventas_abiertas:
        asig = v.asignaciones_mesa.filter(estado='ACTIVA').first()
        mesa_txt = f"Mesa {asig.mesa.codigo_grupo}" if asig else "Sin mesa"
        items_activos = [d for d in v.detalles.all() if not d.anulado]
        resultado.append({
            'id_venta': v.id_venta,
            'estado': v.estado,
            'estado_label': 'Cuenta Solicitada' if v.estado == 'CUENTA_SOLICITADA' else 'Abierta en Mesa',
            'mesa': mesa_txt,
            'mesero': v.mesero.nombre_completo if v.mesero else 'Salón',
            'total': int(v.total),
            'hora': timezone.localtime(v.fecha_hora).strftime('%H:%M'),
            'items': [
                {'nombre': d.producto.nombre, 'cantidad': d.cantidad, 'subtotal': int(d.subtotal)}
                for d in items_activos
            ],
        })
    return resultado


@login_required
@rol_requerido('Administrador', 'Cajero')
@never_cache
def api_pos_mesas(request):
    """Retorna la disponibilidad actualizada de mesas del local sin recargar el carrito."""
    pv = _resolver_pv_pos(request)
    return JsonResponse({'mesas': _serializar_mesas_pv(pv)})


@login_required
@rol_requerido('Administrador', 'Cajero', 'Mesero')
@never_cache
def api_pos_catalogo(request):
    """Retorna los productos activos en tiempo real para detectar desactivaciones o cambios de precio."""
    pv = _resolver_pv_pos(request)
    if not pv and getattr(request.user, 'punto_venta', None):
        pv = request.user.punto_venta
    return JsonResponse({'productos': _serializar_catalogo_pv(pv)})


@login_required
@rol_requerido('Administrador', 'Cajero')
@never_cache
def api_pos_cuentas(request):
    """Retorna las cuentas abiertas y cuentas solicitadas en mesa pendientes de cobro en Caja."""
    pv = _resolver_pv_pos(request)
    return JsonResponse({'cuentas': _serializar_cuentas_pv(pv)})


@login_required
@rol_requerido('Administrador', 'Cajero', 'Mesero', 'Cocinero')
@never_cache
def api_estado_venta(request, venta_id):
    """Retorna el estado vigente de una venta para detectar anulaciones en vivo."""
    venta = get_object_or_404(Venta, id_venta=venta_id)
    return JsonResponse({
        'venta_id': venta.id_venta,
        'estado': venta.estado,
        'estado_display': venta.get_estado_display(),
        'motivo': venta.motivo_incidencia or '',
    })


@login_required
@rol_requerido('Administrador', 'Cajero')
@require_POST
def confirmar_venta(request):
    """
    Procesamiento atómico de la venta (ACID, Requerimientos 8, 9, 10, 11, 12, 13, 14).
    Genera los comprobantes internos correspondientes:
    - Boleta Interna (Cliente)
    - Ticket de Barra (Retiro)
    - Comanda de Cocina (Elaboración propia)
    """
    try:
        data = json.loads(request.body)
    except Exception:
        return JsonResponse({'status': 'error', 'message': 'Datos JSON inválidos.'}, status=400)

    caja_id = data.get('caja_id')
    medio_pago = data.get('medio_pago')
    modalidad_atencion = data.get('modalidad_atencion', 'VENTA_RAPIDA')
    mesa_id = data.get('mesa_id')
    trabajador_id = data.get('trabajador_id') # Para Requerimiento 12 (Consumo interno)
    items = data.get('items', [])

    if not items:
        return JsonResponse({'status': 'error', 'message': 'El carrito de ventas está vacío.'}, status=400)

    # Validar caja abierta perteneciente al cajero en sesión (anti-IDOR)
    caja = Caja.objects.filter(id_caja=caja_id, usuario=request.user, estado='ABIERTA').first()
    if not caja:
        return JsonResponse({'status': 'error', 'message': 'La caja no está abierta, no existe o no pertenece al cajero en sesión.'}, status=400)

    # Validar medio de pago y modalidad de atención
    medios_validos = dict(Venta.MEDIOS_PAGO)
    if medio_pago not in medios_validos:
        return JsonResponse({'status': 'error', 'message': 'Medio de pago no reconocido.'}, status=400)

    if modalidad_atencion not in dict(Venta.MODALIDADES):
        return JsonResponse({'status': 'error', 'message': 'Modalidad de atención no reconocida.'}, status=400)

    # Validar trabajador si es consumo interno (Requerimiento 12)
    usuario_consumidor = None
    if medio_pago == 'CONSUMO_INTERNO':
        if not trabajador_id:
            return JsonResponse({'status': 'error', 'message': 'Debe seleccionar el trabajador para la modalidad de consumo interno.'}, status=400)
        usuario_consumidor = get_object_or_404(Usuario, id_usuario=trabajador_id, activo=True)

    try:
        with transaction.atomic():
            # 1. Crear Venta
            venta = Venta.objects.create(
                caja=caja,
                punto_venta=caja.punto_venta,
                usuario_consumidor=usuario_consumidor,
                medio_pago=medio_pago,
                modalidad_atencion=modalidad_atencion,
                total=Decimal('0.00'),
                estado='REGISTRADA'
            )

            menu_pv = Menu.objects.filter(punto_venta=caja.punto_venta, activo=True).first()
            total_acumulado = Decimal('0.00')
            descuento_total = Decimal('0.00')
            contiene_elaboracion_propia = False
            contiene_productos_barra = False
            detalles_comprobante = []
            detalles_cocina = []
            detalles_barra = []
            detalles_cocina_objs = []

            # 2. Procesar ítems y permitir modificación autorizada de precios
            for item in items:
                prod_id = item.get('producto_id')
                cantidad = int(item.get('cantidad', 1))
                observacion = str(item.get('observacion', '')).strip()
                precio_custom = item.get('precio_custom')

                if cantidad <= 0 or cantidad > 999:
                    raise ValueError('La cantidad de cada producto debe estar entre 1 y 999 unidades.')

                if len(observacion) > 180:
                    raise ValueError('La observación del producto no puede superar los 180 caracteres.')

                producto = Producto.objects.select_for_update().filter(id_producto=prod_id).first()
                en_menu = bool(
                    menu_pv and producto and ItemMenu.objects.filter(menu=menu_pv, producto=producto, activo=True).exists()
                )
                if not producto or not producto.activo or not en_menu:
                    nombre_inactivo = producto.nombre if producto else f"#{prod_id}"
                    raise _ProductoInactivoError(int(prod_id), nombre_inactivo)
                if producto.tipo_producto != 'ELABORACION_PROPIA':
                    observacion = ''
                precio_lista = producto.precio

                if precio_custom is not None and str(precio_custom).strip() != '':
                    precio_cobrado = Decimal(str(precio_custom))
                    if precio_cobrado < 0 or precio_cobrado > Decimal('10000000'):
                        raise ValueError('El precio especial debe estar entre $0 y $10.000.000.')
                else:
                    precio_cobrado = precio_lista

                subtotal = precio_cobrado * cantidad
                if precio_cobrado < precio_lista:
                    descuento_total += (precio_lista - precio_cobrado) * cantidad
                total_acumulado += subtotal

                if producto.tipo_producto == 'ELABORACION_PROPIA':
                    contiene_elaboracion_propia = True
                    detalles_cocina.append({
                        'producto': producto.nombre,
                        'cantidad': cantidad,
                        'observacion': observacion
                    })
                else:
                    contiene_productos_barra = True
                    detalles_barra.append({
                        'producto': producto.nombre,
                        'cantidad': cantidad,
                        'tipo': producto.tipo_producto
                    })

                det_obj = DetalleVenta.objects.create(
                    venta=venta,
                    producto=producto,
                    cantidad=cantidad,
                    precio_original=precio_lista,
                    precio_aplicado=precio_cobrado,
                    subtotal=subtotal,
                    observacion=observacion if observacion else None
                )
                if producto.tipo_producto == 'ELABORACION_PROPIA':
                    detalles_cocina_objs.append(det_obj)

                detalles_comprobante.append({
                    'producto': producto.nombre,
                    'tipo': producto.tipo_producto,
                    'cantidad': cantidad,
                    'precio_unitario': float(precio_cobrado),
                    'subtotal': float(subtotal),
                    'observacion': observacion,
                })

            # 3. Total final
            venta.total = total_acumulado
            venta.save()

            # 4. Asignación de mesa (con unificación opcional para grupos grandes)
            asignacion = None
            mesa_codigo = 'Barra / Retiro'
            if modalidad_atencion == 'CON_MESA':
                if not Mesa.objects.filter(punto_venta=caja.punto_venta, activa=True).exists():
                    raise ValueError(
                        f"El local '{caja.punto_venta.nombre}' opera únicamente en modalidad Venta Rápida (sin mesas habilitadas)."
                    )
                if not mesa_id:
                    raise ValueError('Debe seleccionar una mesa para la atención en mesa.')
                mesa = Mesa.objects.select_for_update().get(
                    id_mesa=mesa_id, punto_venta=caja.punto_venta, activa=True
                )
                if mesa.es_secundaria:
                    raise ValueError(
                        f"La Mesa {mesa.numero_mesa} está unida a la Mesa {mesa.mesa_principal.numero_mesa}. Seleccione la mesa principal."
                    )
                if mesa.esta_ocupada:
                    raise ValueError(f"La Mesa {mesa.numero_mesa} ya está ocupada.")

                mesas_extra_ids = data.get('mesas_extra_ids') or []
                if mesas_extra_ids:
                    if not isinstance(mesas_extra_ids, list):
                        raise ValueError('Formato inválido de mesas adicionales.')
                    extra_ids_limpios = []
                    vistos_extra = {mesa.id_mesa}
                    for mid in mesas_extra_ids:
                        if not str(mid).isdigit():
                            raise ValueError('Identificador de mesa adicional inválido.')
                        mid_int = int(mid)
                        if mid_int not in vistos_extra:
                            vistos_extra.add(mid_int)
                            extra_ids_limpios.append(mid_int)

                    if extra_ids_limpios:
                        extras = list(
                            Mesa.objects.select_for_update()
                            .filter(id_mesa__in=extra_ids_limpios, punto_venta=mesa.punto_venta, activa=True)
                            .order_by('numero_mesa')
                        )
                        if len(extras) != len(extra_ids_limpios):
                            raise ValueError('Una o más mesas adicionales no están disponibles en este local.')
                        for ex in extras:
                            if ex.esta_ocupada or ex.es_secundaria or ex.tiene_unidas:
                                raise ValueError(f"La Mesa {ex.numero_mesa} no está disponible para unificar.")
                        if len(mesa.grupo_mesas) + len(extras) > 6:
                            raise ValueError('Se pueden unificar como máximo 6 mesas por pedido.')
                        for ex in extras:
                            ex.mesa_principal = mesa
                            ex.save(update_fields=['mesa_principal'])

                asignacion = AsignacionMesa.objects.create(
                    mesa=mesa,
                    venta=venta,
                    estado='ACTIVA'
                )
                mesa_codigo = f"Mesa {mesa.codigo_grupo}"

            # 5. Generación automática de Pedido en Cocina
            pedido_cocina = None
            if contiene_elaboracion_propia:
                pedido_cocina = Pedido.objects.create(
                    venta=venta,
                    estado='PENDIENTE'
                )
                if detalles_cocina_objs:
                    DetalleVenta.objects.filter(
                        id_detalle_venta__in=[d.id_detalle_venta for d in detalles_cocina_objs]
                    ).update(pedido=pedido_cocina)

            # 6. Ingreso automático a caja si fue pago en efectivo (Requerimiento 4)
            if medio_pago == 'EFECTIVO':
                MovimientoCaja.objects.create(
                    caja=caja,
                    tipo_movimiento='VENTA',
                    monto=total_acumulado,
                    motivo=f"Cobro Venta #{venta.id_venta}"
                )

            # 7. Generación de los 3 Comprobantes (Requerimientos 10 y 11)
            # Folio con formato oficial similar al comprobante de la empresa (Ej: A20603)
            folio = f"A{venta.id_venta:05d}"
            fecha_str = timezone.now().strftime('%d/%m/%Y %I:%M:%S %p')

            # Datos maestros de Parque Safari según comprobante real
            snapshot_cliente = {
                'empresa': 'SAFARI ADVENTURE',
                'razon_social': 'SAFARI ADVENTURE SAC',
                'rut_rfc': 'RFC: 76.041.631-2',
                'direccion': 'CAMINO PUNTA DE CORTEZ N° 4220 PARCELA N° 38 LOTE B (RUTA H-30)',
                'comuna': 'RANCAGUA, LIBERTADOR GENERAL BERNARDO O\'HIGGINS',
                'cp': 'CP 28200',
                'folio': folio,
                'fecha_hora': fecha_str,
                'orden': mesa_codigo,
                'cajero': request.user.nombre_completo.upper(),
                'punto_venta': caja.punto_venta.nombre,
                'medio_pago': venta.get_medio_pago_display().upper(),
                'trabajador_consumidor': usuario_consumidor.nombre_completo if usuario_consumidor else None,
                'detalles': detalles_comprobante,
                'descuento': float(descuento_total),
                'total': float(total_acumulado),
            }

            comprobante_cliente = Comprobante.objects.create(
                venta=venta,
                pedido=pedido_cocina,
                tipo_comprobante='BOLETA_INTERNA',
                folio=folio,
                cantidad_impresiones=1,
                contenido_original=snapshot_cliente
            )

            # Ticket para Cocina (Requerimiento 10 y 11)
            if contiene_elaboracion_propia:
                snapshot_cocina = {
                    'tipo_ticket': 'COMANDA DE COCINA',
                    'folio': f"COC-{folio}",
                    'fecha_hora': fecha_str,
                    'ubicacion': mesa_codigo,
                    'cajero': request.user.username,
                    'items': detalles_cocina,
                }
                Comprobante.objects.create(
                    venta=venta,
                    pedido=pedido_cocina,
                    tipo_comprobante='COCINA',
                    folio=f"COC-{folio}",
                    cantidad_impresiones=1,
                    contenido_original=snapshot_cocina
                )

            # Ticket para Barra (Requerimiento 10 y 11)
            if contiene_productos_barra:
                snapshot_barra = {
                    'tipo_ticket': 'TICKET RETIRO EN BARRA',
                    'folio': f"BAR-{folio}",
                    'fecha_hora': fecha_str,
                    'ubicacion': mesa_codigo,
                    'cajero': request.user.username,
                    'items': detalles_barra,
                }
                Comprobante.objects.create(
                    venta=venta,
                    pedido=pedido_cocina,
                    tipo_comprobante='PEDIDO_PAGADO',
                    folio=f"BAR-{folio}",
                    cantidad_impresiones=1,
                    contenido_original=snapshot_barra
                )

            # 8. Auditoría
            RegistroAuditoria.objects.create(
                usuario=request.user,
                tabla_afectada='venta',
                id_registro_afectado=venta.id_venta,
                accion='CONFIRMAR_VENTA',
                datos_nuevos={
                    'folio': folio,
                    'total': str(total_acumulado),
                    'medio_pago': medio_pago,
                    'consumo_interno': usuario_consumidor.username if usuario_consumidor else False,
                    'cocina': contiene_elaboracion_propia,
                    'barra': contiene_productos_barra
                }
            )

            return JsonResponse({
                'status': 'success',
                'venta_id': venta.id_venta,
                'folio': folio,
                'comprobante_id': comprobante_cliente.id_comprobante,
                'total': float(total_acumulado),
                'mensaje': 'Venta registrada exitosamente.'
            })

    except _ProductoInactivoError as err:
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
@rol_requerido('Administrador', 'Cajero')
@require_POST
def cobrar_cuenta_mesa(request, venta_id):
    """Cobra una cuenta abierta o solicitada en mesa desde Caja / POS, generando su boleta final."""
    try:
        data = json.loads(request.body)
    except Exception:
        return JsonResponse({'status': 'error', 'message': 'Datos JSON inválidos.'}, status=400)

    caja_id = data.get('caja_id')
    medio_pago = data.get('medio_pago')
    trabajador_id = data.get('trabajador_id')

    caja = Caja.objects.filter(id_caja=caja_id, usuario=request.user, estado='ABIERTA').first()
    if not caja:
        return JsonResponse({'status': 'error', 'message': 'Debe tener su caja abierta para cobrar esta cuenta.'}, status=400)

    medios_cobro = {'EFECTIVO', 'DEBITO', 'CREDITO', 'TRANSFERENCIA', 'CONSUMO_INTERNO'}
    if medio_pago not in medios_cobro:
        return JsonResponse({'status': 'error', 'message': 'Seleccione un medio de pago válido.'}, status=400)

    usuario_consumidor = None
    if medio_pago == 'CONSUMO_INTERNO':
        if not trabajador_id:
            return JsonResponse({'status': 'error', 'message': 'Seleccione el trabajador para consumo interno.'}, status=400)
        usuario_consumidor = get_object_or_404(Usuario, id_usuario=trabajador_id, activo=True)

    with transaction.atomic():
        venta = get_object_or_404(Venta.objects.select_for_update(), id_venta=venta_id)
        if venta.estado not in ('ABIERTA', 'CUENTA_SOLICITADA'):
            return JsonResponse({'status': 'error', 'message': f'La cuenta #{venta.id_venta} ya fue cerrada ({venta.get_estado_display()}).'}, status=400)

        detalles_activos = list(venta.detalles.filter(anulado=False).select_related('producto'))
        if not detalles_activos:
            return JsonResponse({'status': 'error', 'message': 'La cuenta no tiene ítems vigentes para cobrar.'}, status=400)

        total_final = sum(d.subtotal for d in detalles_activos)
        descuento_total = sum(
            (d.precio_original - d.precio_aplicado) * d.cantidad
            for d in detalles_activos if d.precio_aplicado < d.precio_original
        )

        venta.caja = caja
        venta.punto_venta = caja.punto_venta
        venta.medio_pago = medio_pago
        venta.usuario_consumidor = usuario_consumidor
        venta.total = total_final
        venta.estado = 'REGISTRADA'
        venta.save()

        if medio_pago == 'EFECTIVO':
            MovimientoCaja.objects.create(
                caja=caja,
                tipo_movimiento='VENTA',
                monto=total_final,
                motivo=f"Cobro Cuenta Mesa Venta #{venta.id_venta}"
            )

        asig = venta.asignaciones_mesa.filter(estado='ACTIVA').select_related('mesa').first()
        mesa_codigo = f"Mesa {asig.mesa.codigo_grupo}" if asig else "Atención en Mesa"
        folio = f"A{venta.id_venta:05d}"
        fecha_str = timezone.now().strftime('%d/%m/%Y %I:%M:%S %p')

        detalles_comprobante = [
            {
                'producto': d.producto.nombre,
                'tipo': d.producto.tipo_producto,
                'cantidad': d.cantidad,
                'precio_unitario': float(d.precio_aplicado),
                'subtotal': float(d.subtotal),
                'observacion': d.observacion or '',
            }
            for d in detalles_activos
        ]
        primer_pedido = venta.pedidos.exclude(estado='CANCELADO').order_by('id_pedido').first()

        snapshot_cliente = {
            'empresa': 'SAFARI ADVENTURE',
            'razon_social': 'SAFARI ADVENTURE SAC',
            'rut_rfc': 'RFC: 76.041.631-2',
            'direccion': 'CAMINO PUNTA DE CORTEZ N° 4220 PARCELA N° 38 LOTE B (RUTA H-30)',
            'comuna': 'RANCAGUA, LIBERTADOR GENERAL BERNARDO O\'HIGGINS',
            'cp': 'CP 28200',
            'folio': folio,
            'fecha_hora': fecha_str,
            'orden': mesa_codigo,
            'cajero': request.user.nombre_completo.upper(),
            'punto_venta': caja.punto_venta.nombre,
            'medio_pago': venta.get_medio_pago_display().upper(),
            'trabajador_consumidor': usuario_consumidor.nombre_completo if usuario_consumidor else None,
            'detalles': detalles_comprobante,
            'descuento': float(descuento_total),
            'total': float(total_final),
        }

        comprobante_cliente = Comprobante.objects.create(
            venta=venta,
            pedido=primer_pedido,
            tipo_comprobante='BOLETA_INTERNA',
            folio=folio,
            cantidad_impresiones=1,
            contenido_original=snapshot_cliente,
        )

        RegistroAuditoria.objects.create(
            usuario=request.user,
            tabla_afectada='venta',
            id_registro_afectado=venta.id_venta,
            accion='COBRAR_CUENTA_MESA',
            datos_nuevos={
                'folio': folio,
                'total': str(total_final),
                'medio_pago': medio_pago,
                'mesa': mesa_codigo,
            }
        )

    return JsonResponse({
        'status': 'success',
        'venta_id': venta.id_venta,
        'folio': folio,
        'comprobante_id': comprobante_cliente.id_comprobante,
        'total': float(total_final),
        'mensaje': 'Cuenta cobrada exitosamente.',
    })


@login_required
@rol_requerido('Administrador')
@require_POST
def anular_venta(request, venta_id):
    """Anulación controlada de una venta o cuenta abierta con motivo auditable y compensación de caja/cocina/mesa."""
    venta = get_object_or_404(Venta.objects.select_related('caja'), id_venta=venta_id)
    motivo = request.POST.get('motivo', '').strip()

    if venta.estado not in ('REGISTRADA', 'ABIERTA', 'CUENTA_SOLICITADA'):
        messages.warning(request, f"La venta #{venta.id_venta} ya se encuentra en estado {venta.get_estado_display()}.")
        return redirect('admin_panel')

    if len(motivo) < 5 or len(motivo) > 150:
        messages.error(request, 'El motivo de anulación debe tener entre 5 y 150 caracteres.')
        return redirect('admin_panel')

    with transaction.atomic():
        estado_previo = venta.estado
        venta.estado = 'ANULADA'
        venta.motivo_incidencia = motivo
        venta.save(update_fields=['estado', 'motivo_incidencia'])

        if estado_previo == 'REGISTRADA' and venta.caja_id and venta.medio_pago == 'EFECTIVO' and venta.caja.estado == 'ABIERTA':
            MovimientoCaja.objects.create(
                caja=venta.caja,
                tipo_movimiento='EGRESO',
                monto=venta.total,
                motivo=f"Anulación Venta #{venta.id_venta}: {motivo}"[:200],
            )

        # Cancelar comandas activas de cocina para alertar en vivo al monitor
        venta.pedidos.filter(estado__in=['PENDIENTE', 'EN_PREPARACION', 'PREPARADO']).update(
            estado='CANCELADO',
            motivo_cancelacion=f"Anulación Admin: {motivo}"[:200],
        )

        asig = venta.asignaciones_mesa.filter(estado='ACTIVA').select_related('mesa').first()
        if asig:
            asig.estado = 'LIBERADA'
            asig.fecha_liberacion = timezone.now()
            asig.save()
            asig.mesa.mesas_unidas.update(mesa_principal=None)

        RegistroAuditoria.objects.create(
            usuario=request.user,
            tabla_afectada='venta',
            id_registro_afectado=venta.id_venta,
            accion='ANULAR_VENTA',
            datos_anteriores={'estado': estado_previo, 'total': str(venta.total)},
            datos_nuevos={'estado': 'ANULADA', 'motivo': motivo},
        )

    messages.success(request, f"Venta #{venta.id_venta} anulada correctamente.")
    return redirect('admin_panel')


def _datos_consumos_internos(trabajador_id_raw):
    """Retorna trabajadores y consumos internos filtrados opcionalmente por trabajador_id."""
    todos_trabajadores = Usuario.objects.filter(activo=True).order_by('nombre_completo')
    trabajador_sel = None
    if trabajador_id_raw and str(trabajador_id_raw).isdigit():
        trabajador_sel = Usuario.objects.filter(id_usuario=int(trabajador_id_raw), activo=True).first()

    qs_resumen = Usuario.objects.filter(activo=True).select_related('rol', 'punto_venta')
    qs_ventas = Venta.objects.filter(medio_pago='CONSUMO_INTERNO', estado='REGISTRADA')
    if trabajador_sel:
        qs_resumen = qs_resumen.filter(id_usuario=trabajador_sel.id_usuario)
        qs_ventas = qs_ventas.filter(usuario_consumidor=trabajador_sel)

    trabajadores = qs_resumen.annotate(
        total_consumido=Sum('consumos_internos__total', filter=Q(consumos_internos__estado='REGISTRADA')),
        cantidad_consumos=Count('consumos_internos', filter=Q(consumos_internos__estado='REGISTRADA'))
    ).order_by('-total_consumido', 'nombre_completo')

    consumos = qs_ventas.select_related(
        'usuario_consumidor', 'caja__usuario'
    ).prefetch_related('detalles__producto').order_by('-fecha_hora')

    total_general = qs_ventas.aggregate(Sum('total'))['total__sum'] or Decimal('0.00')
    return todos_trabajadores, trabajador_sel, trabajadores, consumos, total_general


@login_required
@rol_requerido('Administrador')
@never_cache
def consumos_internos_panel(request):
    """
    Gestión y consulta de consumos internos del personal ("Fiado").
    Muestra el detalle y monto acumulado por cada trabajador.
    """
    todos_trabajadores, trabajador_sel, trabajadores, consumos, total_general_fiado = _datos_consumos_internos(
        request.GET.get('trabajador_id', '').strip()
    )

    return render(request, 'ventas/consumos_internos.html', {
        'todos_trabajadores': todos_trabajadores,
        'trabajador_seleccionado': trabajador_sel,
        'trabajadores': trabajadores,
        'consumos_recientes': consumos[:30],
        'total_general_fiado': total_general_fiado,
    })


def _csv_safe(val):
    """Neutraliza inyección de fórmulas en Excel al exportar celdas CSV."""
    s = '' if val is None else str(val)
    if s and s[0] in ('=', '+', '-', '@', '\t', '\r'):
        return "'" + s
    return s


def _parsear_rango_fechas(request, emitir_mensajes=True):
    """Parsea fecha_inicio y fecha_fin con respaldo seguro a la fecha local actual."""
    from datetime import date as _date, datetime as _datetime, time as _time, timedelta as _timedelta
    hoy = timezone.localdate()
    fecha_inicio_raw = request.GET.get('fecha_inicio', str(hoy)).strip()
    fecha_fin_raw = request.GET.get('fecha_fin', str(hoy)).strip()
    try:
        d_ini = _date.fromisoformat(fecha_inicio_raw)
        d_fin = _date.fromisoformat(fecha_fin_raw)
        if d_ini > d_fin:
            if emitir_mensajes:
                messages.warning(request, 'La fecha inicial no puede ser posterior a la fecha final. Se ajustó automáticamente.')
            d_ini, d_fin = d_fin, d_ini
    except ValueError:
        if emitir_mensajes:
            messages.error(request, 'Formato de fecha inválido. Mostrando resultados de hoy.')
        d_ini = hoy
        d_fin = hoy
    dt_inicio = timezone.make_aware(_datetime.combine(d_ini, _time.min))
    dt_fin_excl = timezone.make_aware(_datetime.combine(d_fin + _timedelta(days=1), _time.min))
    return d_ini.isoformat(), d_fin.isoformat(), dt_inicio, dt_fin_excl


@login_required
@rol_requerido('Administrador')
@never_cache
def reportes_estadisticas(request):
    """
    Reportes y estadísticas operativas del parque:
    - Ventas realizadas por fecha, punto de venta y medio de pago.
    - Ranking de productos más vendidos.
    - Tiempos de espera y entrega promedio en cocina.
    """
    fecha_inicio, fecha_fin, dt_inicio, dt_fin_excl = _parsear_rango_fechas(request, emitir_mensajes=True)

    ventas_query = Venta.objects.filter(
        fecha_hora__gte=dt_inicio,
        fecha_hora__lt=dt_fin_excl,
        estado='REGISTRADA'
    )

    total_ventas_periodo = ventas_query.aggregate(Sum('total'))['total__sum'] or Decimal('0.00')
    cantidad_ventas_periodo = ventas_query.count()

    ventas_por_pago = ventas_query.values('medio_pago').annotate(
        total=Sum('total'),
        cantidad=Count('id_venta')
    ).order_by('-total')

    ventas_por_local = ventas_query.values('caja__punto_venta__nombre').annotate(
        total=Sum('total'),
        cantidad=Count('id_venta')
    ).order_by('-total')

    top_productos = DetalleVenta.objects.filter(
        venta__fecha_hora__gte=dt_inicio,
        venta__fecha_hora__lt=dt_fin_excl,
        venta__estado='REGISTRADA',
        anulado=False,
    ).values('producto__nombre', 'producto__tipo_producto').annotate(
        cantidad_total=Sum('cantidad'),
        recaudacion_total=Sum('subtotal')
    ).order_by('-cantidad_total')[:10]

    pedidos_entregados = Pedido.objects.filter(
        estado='ENTREGADO',
        fecha_registro__gte=dt_inicio,
        fecha_registro__lt=dt_fin_excl
    )

    tiempos_minutos = []
    for p in pedidos_entregados:
        if p.fecha_entrega and p.fecha_registro:
            m = (p.fecha_entrega - p.fecha_registro).total_seconds() / 60
            tiempos_minutos.append(m)

    tiempo_promedio_entrega = round(sum(tiempos_minutos) / len(tiempos_minutos), 1) if tiempos_minutos else 0

    incidencias_ventas = Venta.objects.filter(
        fecha_hora__gte=dt_inicio,
        fecha_hora__lt=dt_fin_excl,
        estado__in=['ANULADA', 'FUGA'],
    ).select_related('punto_venta', 'caja__punto_venta', 'mesero').order_by('-fecha_hora')

    pedidos_cancelados_cocina = Pedido.objects.filter(
        estado='CANCELADO',
        fecha_registro__gte=dt_inicio,
        fecha_registro__lt=dt_fin_excl,
    ).select_related('venta__punto_venta', 'venta__caja__punto_venta').order_by('-fecha_registro')

    return render(request, 'ventas/reportes_estadisticas.html', {
        'fecha_inicio': fecha_inicio,
        'fecha_fin': fecha_fin,
        'total_ventas_periodo': total_ventas_periodo,
        'cantidad_ventas_periodo': cantidad_ventas_periodo,
        'ventas_por_pago': ventas_por_pago,
        'ventas_por_local': ventas_por_local,
        'top_productos': top_productos,
        'tiempo_promedio_entrega': tiempo_promedio_entrega,
        'total_pedidos_analizados': len(tiempos_minutos),
        'incidencias_ventas': incidencias_ventas,
        'pedidos_cancelados_cocina': pedidos_cancelados_cocina,
    })


@login_required
@rol_requerido('Administrador')
@never_cache
def exportar_consumos_internos_csv(request):
    """Exporta el resumen acumulado y detalle de consumos internos del personal en CSV para Excel."""
    _, trabajador_sel, trabajadores, consumos, _ = _datos_consumos_internos(
        request.GET.get('trabajador_id', '').strip()
    )
    sufijo = f"_{trabajador_sel.username}" if trabajador_sel else ""
    response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = f'attachment; filename="consumos_internos{sufijo}_parque_safari.csv"'
    response.write('\ufeff')
    writer = csv.writer(response, delimiter=';')

    writer.writerow(['RESUMEN ACUMULADO POR TRABAJADOR - PARQUE SAFARI'])
    writer.writerow(['Trabajador', 'Usuario', 'Rol', 'Punto de Venta Base', 'Cantidad Consumos', 'Total Acumulado ($)'])

    for t in trabajadores:
        writer.writerow([
            _csv_safe(t.nombre_completo),
            _csv_safe(t.username),
            _csv_safe(t.rol.nombre_rol if t.rol else 'Sin Rol'),
            _csv_safe(t.punto_venta.nombre if t.punto_venta else 'Global'),
            t.cantidad_consumos or 0,
            int(t.total_consumido or 0),
        ])

    writer.writerow([])
    writer.writerow(['DETALLE DE CONSUMOS INTERNOS REGISTRADOS'])
    writer.writerow(['ID Venta', 'Fecha y Hora', 'Trabajador', 'Cajero Emisor', 'Detalle Productos', 'Total ($)'])

    for v in consumos:
        detalle = ', '.join(f"{d.cantidad}x {d.producto.nombre} (${int(d.subtotal)})" for d in v.detalles.all())
        writer.writerow([
            v.id_venta,
            timezone.localtime(v.fecha_hora).strftime('%d/%m/%Y %H:%M:%S'),
            _csv_safe(v.usuario_consumidor.nombre_completo if v.usuario_consumidor else ''),
            _csv_safe(v.caja.usuario.nombre_completo if v.caja_id else '-'),
            _csv_safe(detalle),
            int(v.total),
        ])

    return response


@login_required
@rol_requerido('Administrador')
@never_cache
def exportar_reportes_csv(request):
    """Exporta las ventas y métricas del período consultado en CSV compatible con Excel."""
    fecha_inicio, fecha_fin, dt_inicio, dt_fin_excl = _parsear_rango_fechas(request, emitir_mensajes=False)
    response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = f'attachment; filename="reporte_ventas_{fecha_inicio}_a_{fecha_fin}.csv"'
    response.write('\ufeff')
    writer = csv.writer(response, delimiter=';')

    writer.writerow([f'REPORTE DE VENTAS PARQUE SAFARI ({fecha_inicio} a {fecha_fin})'])
    writer.writerow(['ID Venta', 'Fecha y Hora', 'Punto de Venta', 'Cajero', 'Medio de Pago', 'Modalidad', 'Detalle', 'Total ($)'])

    ventas = Venta.objects.filter(
        fecha_hora__gte=dt_inicio,
        fecha_hora__lt=dt_fin_excl,
        estado='REGISTRADA'
    ).select_related('punto_venta', 'caja__punto_venta', 'caja__usuario').prefetch_related('detalles__producto').order_by('-fecha_hora')

    medios_map = dict(Venta.MEDIOS_PAGO)
    modal_map = dict(Venta.MODALIDADES)
    for v in ventas:
        detalle = ', '.join(f"{d.cantidad}x {d.producto.nombre}" for d in v.detalles.all())
        writer.writerow([
            v.id_venta,
            timezone.localtime(v.fecha_hora).strftime('%d/%m/%Y %H:%M:%S'),
            _csv_safe(v.nombre_punto_venta),
            _csv_safe(v.caja.usuario.nombre_completo if v.caja_id else '-'),
            _csv_safe(medios_map.get(v.medio_pago, v.medio_pago)),
            _csv_safe(modal_map.get(v.modalidad_atencion, v.modalidad_atencion)),
            _csv_safe(detalle),
            int(v.total),
        ])

    return response
