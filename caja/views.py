from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache
from django.db import transaction
from django.db.models import Sum, Count
from django.utils import timezone
from decimal import Decimal
from usuarios.decorators import rol_requerido
from .models import Jornada, Caja, MovimientoCaja
from catalogo.models import PuntoVenta
from auditoria.models import RegistroAuditoria
from ventas.models import Venta
from ventas.views import _ultimas_ventas_con_comprobante
from cocina.models import Pedido
from mesas.models import AsignacionMesa


def _obtener_pv_contexto(request):
    """Retorna el punto de venta del usuario o el seleccionado/principal para Administrador."""
    user = request.user
    if user.punto_venta:
        return user.punto_venta
    if not user.tiene_rol('Administrador'):
        return None
    pv_id = request.GET.get('pv') or request.POST.get('pv') or request.POST.get('next_pv')
    if pv_id and str(pv_id).isdigit():
        pv = PuntoVenta.objects.filter(id_punto_venta=int(pv_id), activo=True).first()
        if pv:
            return pv
    return (
        PuntoVenta.objects.filter(activo=True, nombre='Restaurante Principal').first()
        or PuntoVenta.objects.filter(activo=True).order_by('id_punto_venta').first()
    )


def _redirect_caja_panel(request):
    """Redirige a caja_panel preservando el parámetro ?pv= para el Administrador."""
    next_pv = request.POST.get('next_pv')
    if next_pv and str(next_pv).isdigit():
        return redirect(f"{reverse('caja_panel')}?pv={int(next_pv)}")
    return redirect('caja_panel')


@login_required
@rol_requerido('Administrador', 'Cajero')
@never_cache
def caja_panel(request):
    """Panel operativo de Cajas y Jornada para el Cajero (HU-09, HU-11)"""
    user = request.user
    pv = _obtener_pv_contexto(request)

    if not pv and not user.tiene_rol('Administrador'):
        messages.warning(request, 'No tienes asignado un Punto de Venta. Contacta al Administrador.')
        return render(request, 'caja/panel_caja.html', {'sin_pv': True})

    # Buscar jornada activa del punto de venta (RN-02)
    jornada_activa = Jornada.objects.filter(punto_venta=pv, estado='ABIERTA').first() if pv else None

    # Buscar caja activa del cajero en sesión (RN-03)
    caja_activa = None
    if jornada_activa:
        caja_activa = Caja.objects.filter(jornada=jornada_activa, usuario=user, estado='ABIERTA').first()

    # Movimientos recientes de la caja activa
    movimientos = caja_activa.movimientos.all().order_by('-fecha_hora')[:10] if caja_activa else []
    monto_esperado = caja_activa.calcular_monto_esperado() if caja_activa else Decimal('0.00')
    variacion_efectivo = (monto_esperado - caja_activa.monto_inicial) if caja_activa else Decimal('0.00')

    # Historial de cajas de la jornada
    cajas_jornada = jornada_activa.cajas.select_related('usuario').all() if jornada_activa else []

    # Desglose de ventas del turno por medio de pago y últimas boletas emitidas
    desglose_pagos = []
    total_vendido_turno = Decimal('0.00')
    cantidad_ventas_turno = 0
    ultimas_ventas_caja = []
    if caja_activa:
        ventas_caja = Venta.objects.filter(caja=caja_activa, estado='REGISTRADA')
        agg_pagos = {
            row['medio_pago']: row
            for row in ventas_caja.values('medio_pago').annotate(
                total=Sum('total'), cantidad=Count('id_venta')
            )
        }
        for cod, etiqueta in Venta.MEDIOS_PAGO:
            row = agg_pagos.get(cod)
            monto = row['total'] if row and row['total'] else Decimal('0.00')
            cant = row['cantidad'] if row else 0
            total_vendido_turno += monto
            cantidad_ventas_turno += cant
            desglose_pagos.append({
                'codigo': cod,
                'etiqueta': etiqueta,
                'cantidad': cant,
                'total': monto,
            })
        ultimas_ventas_caja = _ultimas_ventas_con_comprobante(caja_activa, limite=6)

    # Resumen consolidado de cajas de todos los locales para el Administrador
    cajas_jornada_resumen = []
    if user.tiene_rol('Administrador'):
        cajas_activas_jornada = (
            Caja.objects.filter(jornada__estado='ABIERTA')
            .select_related('usuario', 'punto_venta', 'jornada')
            .order_by('punto_venta__nombre', '-fecha_apertura')
        )
        for c in cajas_activas_jornada:
            esp = c.calcular_monto_esperado() if c.estado == 'ABIERTA' else c.monto_final_esperado
            cajas_jornada_resumen.append({
                'caja': c,
                'esperado': esp,
            })

    puntos_venta = PuntoVenta.objects.filter(activo=True).order_by('id_punto_venta')
    total_pvs_activos = puntos_venta.count()
    jornadas_abiertas_count = Jornada.objects.filter(punto_venta__activo=True, estado='ABIERTA').values('punto_venta_id').distinct().count()
    todas_jornadas_abiertas = total_pvs_activos > 0 and jornadas_abiertas_count >= total_pvs_activos

    return render(request, 'caja/panel_caja.html', {
        'punto_venta': pv,
        'puntos_venta': puntos_venta,
        'jornada_activa': jornada_activa,
        'caja_activa': caja_activa,
        'movimientos': movimientos,
        'monto_esperado': monto_esperado,
        'variacion_efectivo': variacion_efectivo,
        'desglose_pagos': desglose_pagos,
        'total_vendido_turno': total_vendido_turno,
        'cantidad_ventas_turno': cantidad_ventas_turno,
        'ultimas_ventas_caja': ultimas_ventas_caja,
        'cajas_jornada': cajas_jornada,
        'cajas_jornada_resumen': cajas_jornada_resumen,
        'jornadas_abiertas_count': jornadas_abiertas_count,
        'total_pvs_activos': total_pvs_activos,
        'todas_jornadas_abiertas': todas_jornadas_abiertas,
    })


@login_required
@rol_requerido('Administrador', 'Cajero')
@require_POST
def abrir_jornada(request):
    """Apertura única global de jornada en todos los puntos de venta activos (RN-02, Req. 3)"""
    with transaction.atomic():
        pvs_activos = list(PuntoVenta.objects.filter(activo=True).order_by('id_punto_venta'))
        if not pvs_activos:
            messages.error(request, 'No existen puntos de venta activos configurados en el sistema.')
            return _redirect_caja_panel(request)

        pvs_ya_abiertos = set(
            Jornada.objects.filter(punto_venta__in=pvs_activos, estado='ABIERTA').values_list('punto_venta_id', flat=True)
        )
        pvs_pendientes = [p for p in pvs_activos if p.id_punto_venta not in pvs_ya_abiertos]

        if not pvs_pendientes:
            messages.error(request, 'Ya existe una jornada diaria abierta para todos los puntos de venta.')
            return _redirect_caja_panel(request)

        jornadas_creadas = []
        for pv_obj in pvs_pendientes:
            j = Jornada.objects.create(
                punto_venta=pv_obj,
                usuario_apertura=request.user,
                estado='ABIERTA'
            )
            jornadas_creadas.append(j)

        RegistroAuditoria.objects.create(
            usuario=request.user,
            tabla_afectada='jornada',
            id_registro_afectado=jornadas_creadas[0].id_jornada,
            accion='APERTURA_JORNADA',
            datos_nuevos={
                'global': True,
                'puntos_venta': [p.nombre for p in pvs_pendientes],
                'ids_jornada': [j.id_jornada for j in jornadas_creadas],
            }
        )

    messages.success(
        request,
        f"Jornada diaria iniciada exitosamente para todos los puntos de venta activos ({len(jornadas_creadas)} locales)."
    )
    return _redirect_caja_panel(request)


@login_required
@rol_requerido('Administrador', 'Cajero')
@require_POST
def abrir_caja(request):
    """Apertura de caja individual asociada a la jornada activa (RN-03, HU-11)"""
    jornada_id = request.POST.get('jornada_id')
    jornada = get_object_or_404(Jornada, id_jornada=jornada_id, estado='ABIERTA')

    # Validar que el usuario no tenga ya una caja abierta
    if Caja.objects.filter(jornada=jornada, usuario=request.user, estado='ABIERTA').exists():
        messages.warning(request, 'Ya tienes una caja individual activa en esta jornada.')
        return _redirect_caja_panel(request)

    monto_inicial_str = request.POST.get('monto_inicial', '0').strip()
    try:
        monto_inicial = Decimal(monto_inicial_str)
        if monto_inicial < 0 or monto_inicial > Decimal('50000000'):
            raise ValueError
    except Exception:
        messages.error(request, 'El monto inicial debe estar entre $0 y $50.000.000.')
        return _redirect_caja_panel(request)

    caja = Caja.objects.create(
        jornada=jornada,
        punto_venta=jornada.punto_venta,
        usuario=request.user,
        monto_inicial=monto_inicial,
        estado='ABIERTA'
    )
    RegistroAuditoria.objects.create(
        usuario=request.user,
        tabla_afectada='caja',
        id_registro_afectado=caja.id_caja,
        accion='APERTURA_CAJA',
        datos_nuevos={'monto_inicial': str(monto_inicial), 'caja_id': caja.id_caja}
    )
    messages.success(request, f"Caja #{caja.id_caja} abierta con éxito. Fondo inicial: ${monto_inicial:,.0f}.")
    return _redirect_caja_panel(request)


@login_required
@rol_requerido('Administrador', 'Cajero')
@require_POST
def cerrar_caja(request):
    """Cierre y cuadratura de caja individual (RN-04, HU-12)"""
    caja_id = request.POST.get('caja_id')
    caja = get_object_or_404(Caja, id_caja=caja_id, usuario=request.user, estado='ABIERTA')

    monto_real_str = request.POST.get('monto_real', '0').strip()
    try:
        monto_real = Decimal(monto_real_str)
        if monto_real < 0 or monto_real > Decimal('100000000'):
            raise ValueError
    except Exception:
        messages.error(request, 'El monto real declarado debe estar entre $0 y $100.000.000.')
        return _redirect_caja_panel(request)

    monto_esperado = caja.calcular_monto_esperado()
    diferencia = monto_real - monto_esperado

    caja.monto_final_esperado = monto_esperado
    caja.monto_real = monto_real
    caja.diferencia = diferencia
    caja.fecha_cierre = timezone.now()
    caja.estado = 'CERRADA'
    caja.save()

    RegistroAuditoria.objects.create(
        usuario=request.user,
        tabla_afectada='caja',
        id_registro_afectado=caja.id_caja,
        accion='CIERRE_CAJA',
        datos_nuevos={
            'monto_esperado': str(monto_esperado),
            'monto_real': str(monto_real),
            'diferencia': str(diferencia)
        }
    )
    diff_msg = f"Diferencia: ${diferencia:,.0f}" if diferencia == 0 else f"Descuadre: ${diferencia:,.0f}"
    messages.success(request, f"Caja #{caja.id_caja} cerrada. Esperado: ${monto_esperado:,.0f} | Declarado: ${monto_real:,.0f} | {diff_msg}")
    return _redirect_caja_panel(request)


@login_required
@rol_requerido('Administrador', 'Cajero')
@require_POST
def registrar_movimiento(request):
    """Registro manual de ingreso o egreso de caja con justificación auditable"""
    caja_id = request.POST.get('caja_id')
    caja = get_object_or_404(Caja, id_caja=caja_id, usuario=request.user, estado='ABIERTA')

    tipo = request.POST.get('tipo_movimiento', '').strip()
    monto_str = request.POST.get('monto', '0').strip()
    motivo = request.POST.get('motivo', '').strip()

    if tipo not in ('INGRESO', 'EGRESO'):
        messages.error(request, 'Tipo de movimiento no válido. Debe seleccionar Ingreso o Egreso.')
        return _redirect_caja_panel(request)

    if len(motivo) < 5 or len(motivo) > 120:
        messages.error(request, 'Debe especificar un motivo descriptivo (entre 5 y 120 caracteres).')
        return _redirect_caja_panel(request)

    try:
        monto = Decimal(monto_str)
        if monto <= 0 or monto > Decimal('50000000'):
            raise ValueError
    except Exception:
        messages.error(request, 'El monto debe ser mayor a $0 y no superar $50.000.000.')
        return _redirect_caja_panel(request)

    MovimientoCaja.objects.create(
        caja=caja,
        tipo_movimiento=tipo,
        monto=monto,
        motivo=motivo
    )
    RegistroAuditoria.objects.create(
        usuario=request.user,
        tabla_afectada='movimiento_caja',
        id_registro_afectado=caja.id_caja,
        accion='MOVIMIENTO_CAJA_MANUAL',
        datos_nuevos={'tipo': tipo, 'monto': str(monto), 'motivo': motivo}
    )
    messages.success(request, f"Movimiento de {tipo} por ${monto:,.0f} registrado exitosamente.")
    return _redirect_caja_panel(request)


@login_required
@rol_requerido('Administrador')
@require_POST
def cerrar_jornada(request):
    """Cierre global de jornadas diarias con doble validación: cajas, cuentas, cocina y confirmación escrita."""
    jornada_id = request.POST.get('jornada_id')
    if jornada_id:
        get_object_or_404(Jornada, id_jornada=jornada_id, estado='ABIERTA')

    confirmacion = request.POST.get('confirmacion_cierre', '').strip().upper()
    if confirmacion != 'CERRAR':
        messages.error(request, 'Segunda validación fallida: debe confirmar escribiendo la palabra CERRAR para finalizar la jornada.')
        return _redirect_caja_panel(request)

    with transaction.atomic():
        cajas_abiertas = Caja.objects.filter(jornada__estado='ABIERTA', estado='ABIERTA').select_related('usuario', 'punto_venta')
        if cajas_abiertas.exists():
            nombres = ", ".join(f"{c.usuario.nombre_completo} ({c.punto_venta.nombre})" for c in cajas_abiertas)
            messages.error(request, f"No se puede cerrar la jornada: aún existen cajas abiertas ({nombres}).")
            return _redirect_caja_panel(request)

        cuentas_pendientes = Venta.objects.filter(estado__in=['ABIERTA', 'CUENTA_SOLICITADA']).count()
        pedidos_activos = Pedido.objects.filter(
            estado__in=['PENDIENTE', 'EN_PREPARACION', 'PREPARADO'],
            venta__estado__in=['REGISTRADA', 'ABIERTA', 'CUENTA_SOLICITADA'],
        ).count()
        mesas_ocupadas = AsignacionMesa.objects.filter(estado='ACTIVA').count()

        if cuentas_pendientes or pedidos_activos or mesas_ocupadas:
            detalles = []
            if cuentas_pendientes:
                detalles.append(f"{cuentas_pendientes} cuenta(s) en mesa sin cobrar")
            if pedidos_activos:
                detalles.append(f"{pedidos_activos} pedido(s) activos en cocina o despacho")
            if mesas_ocupadas:
                detalles.append(f"{mesas_ocupadas} mesa(s) aún ocupadas en salón")
            messages.error(
                request,
                "Segunda validación de cierre bloqueada: aún quedan " + ", ".join(detalles) + ". Resuélvalos antes de cerrar la jornada."
            )
            return _redirect_caja_panel(request)

        jornadas_abiertas = list(Jornada.objects.filter(estado='ABIERTA').select_related('punto_venta'))
        if not jornadas_abiertas:
            messages.info(request, 'No hay jornadas abiertas para cerrar.')
            return _redirect_caja_panel(request)

        ahora = timezone.now()
        ids_cerradas = []
        for j in jornadas_abiertas:
            j.estado = 'CERRADA'
            j.fecha_cierre = ahora
            j.usuario_cierre = request.user
            j.save()
            ids_cerradas.append(j.id_jornada)

        RegistroAuditoria.objects.create(
            usuario=request.user,
            tabla_afectada='jornada',
            id_registro_afectado=ids_cerradas[0],
            accion='CIERRE_JORNADA',
            datos_nuevos={'global': True, 'jornadas_cerradas': ids_cerradas, 'doble_validacion': True}
        )

    messages.success(request, f"Jornada diaria cerrada con éxito en todos los puntos de venta ({len(ids_cerradas)} locales).")
    return _redirect_caja_panel(request)
