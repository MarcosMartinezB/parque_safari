from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache
from django.http import JsonResponse
from django.utils import timezone
from django.contrib import messages
from django.db.models import Q

from usuarios.decorators import rol_requerido
from .models import Pedido
from auditoria.models import RegistroAuditoria

ESTADOS_VENTA_COCINA = ('REGISTRADA', 'ABIERTA', 'CUENTA_SOLICITADA')


@login_required
@rol_requerido('Administrador', 'Cocinero')
@never_cache
def cocina_panel(request):
    """
    Monitor táctil de cocina.
    Despliega comandas activas (pendientes y en preparación) por orden de llegada.
    """
    pedidos_pendientes = list(
        Pedido.objects.filter(
            estado__in=['PENDIENTE', 'EN_PREPARACION'],
            venta__estado__in=ESTADOS_VENTA_COCINA,
        ).select_related(
            'venta__punto_venta', 'venta__caja__punto_venta', 'venta__mesero'
        ).prefetch_related(
            'venta__detalles__producto',
            'detalles_cocina__producto',
            'venta__asignaciones_mesa__mesa__mesas_unidas',
            'venta__asignaciones_mesa__mesa__mesa_principal',
        ).order_by('fecha_registro')
    )
    count_pendientes = sum(1 for p in pedidos_pendientes if p.estado == 'PENDIENTE')
    count_preparando = sum(1 for p in pedidos_pendientes if p.estado == 'EN_PREPARACION')

    pedidos_preparados = Pedido.objects.filter(
        estado='PREPARADO',
        venta__estado__in=ESTADOS_VENTA_COCINA,
    ).select_related(
        'venta__punto_venta', 'venta__caja__punto_venta', 'venta__mesero'
    ).prefetch_related(
        'venta__detalles__producto',
        'detalles_cocina__producto',
        'venta__asignaciones_mesa__mesa__mesas_unidas',
        'venta__asignaciones_mesa__mesa__mesa_principal',
    ).order_by('-fecha_preparado')[:10]

    return render(request, 'cocina/panel_cocina.html', {
        'pedidos_pendientes': pedidos_pendientes,
        'count_pendientes': count_pendientes,
        'count_preparando': count_preparando,
        'pedidos_preparados': pedidos_preparados,
    })


@login_required
@rol_requerido('Administrador', 'Cocinero')
@require_POST
def iniciar_preparacion(request, pedido_id):
    """
    Transición de estado de PENDIENTE a EN_PREPARACION.
    Informa al salón en tiempo real que la cocina tomó la comanda.
    """
    pedido = get_object_or_404(Pedido, id_pedido=pedido_id)

    if pedido.venta.estado not in ESTADOS_VENTA_COCINA:
        messages.warning(request, f"La venta asociada al pedido #{pedido.id_pedido} fue cancelada o anulada.")
        return redirect('cocina_panel')

    if pedido.estado != 'PENDIENTE':
        messages.warning(request, f"El pedido #{pedido.id_pedido} ya se encuentra en estado '{pedido.get_estado_display()}'.")
        return redirect('cocina_panel')

    pedido.estado = 'EN_PREPARACION'
    pedido.save(update_fields=['estado'])

    RegistroAuditoria.objects.create(
        usuario=request.user,
        tabla_afectada='pedido',
        id_registro_afectado=pedido.id_pedido,
        accion='INICIAR_PREPARACION',
        datos_anteriores={'estado': 'PENDIENTE'},
        datos_nuevos={'estado': 'EN_PREPARACION'},
    )

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success', 'pedido_id': pedido.id_pedido, 'nuevo_estado': 'EN_PREPARACION'})

    messages.success(request, f"Comanda #{pedido.id_pedido} marcada EN PREPARACIÓN. El salón ya visualiza el avance.")
    return redirect('cocina_panel')


@login_required
@rol_requerido('Administrador', 'Cocinero')
@require_POST
def marcar_preparado(request, pedido_id):
    """
    Transición de estado desde PENDIENTE o EN_PREPARACION hacia PREPARADO.
    Registra marca temporal de preparación y notifica al salón.
    """
    pedido = get_object_or_404(Pedido, id_pedido=pedido_id)

    if pedido.venta.estado not in ESTADOS_VENTA_COCINA:
        messages.warning(request, f"La venta asociada al pedido #{pedido.id_pedido} fue cancelada o anulada.")
        return redirect('cocina_panel')

    if pedido.estado not in ('PENDIENTE', 'EN_PREPARACION'):
        messages.warning(request, f"El pedido #{pedido.id_pedido} ya se encuentra en estado '{pedido.get_estado_display()}'.")
        return redirect('cocina_panel')

    estado_anterior = pedido.estado
    pedido.estado = 'PREPARADO'
    pedido.fecha_preparado = timezone.now()
    pedido.save()

    RegistroAuditoria.objects.create(
        usuario=request.user,
        tabla_afectada='pedido',
        id_registro_afectado=pedido.id_pedido,
        accion='MARCAR_PREPARADO',
        datos_anteriores={'estado': estado_anterior},
        datos_nuevos={'estado': 'PREPARADO', 'fecha_preparado': str(pedido.fecha_preparado)},
    )

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'status': 'success', 'pedido_id': pedido.id_pedido, 'nuevo_estado': 'PREPARADO'})

    messages.success(request, f"¡Pedido #{pedido.id_pedido} marcado como PREPARADO!")
    return redirect('cocina_panel')


@login_required
@rol_requerido('Administrador', 'Cocinero')
def api_pedidos_pendientes(request):
    """API ligera para refresco automático táctil en pantalla de cocina"""
    pedidos = Pedido.objects.filter(
        estado__in=['PENDIENTE', 'EN_PREPARACION'],
        venta__estado__in=ESTADOS_VENTA_COCINA,
    ).select_related(
        'venta__punto_venta', 'venta__caja__punto_venta', 'venta__mesero'
    ).prefetch_related(
        'venta__detalles__producto',
        'detalles_cocina__producto',
        'venta__asignaciones_mesa__mesa__mesas_unidas',
        'venta__asignaciones_mesa__mesa__mesa_principal',
    ).order_by('fecha_registro')

    resultado = []
    for p in pedidos:
        asig = p.venta.asignaciones_mesa.filter(estado='ACTIVA').first()
        mesa_str = f"MESA {asig.mesa.codigo_grupo}" if asig else "Retiro en Barra"
        items = []
        for d in p.items_cocina:
            items.append({
                'nombre': d.producto.nombre,
                'cantidad': d.cantidad,
                'observacion': d.observacion or '',
            })
        resultado.append({
            'id_pedido': p.id_pedido,
            'venta_id': p.venta_id,
            'estado': p.estado,
            'es_adicion': p.es_adicion,
            'punto_venta': p.venta.nombre_punto_venta,
            'mesa': mesa_str,
            'hora': p.fecha_registro.strftime('%H:%M:%S'),
            'items': items,
        })

    preparados = Pedido.objects.filter(
        estado='PREPARADO',
        venta__estado__in=ESTADOS_VENTA_COCINA,
    ).prefetch_related(
        'venta__asignaciones_mesa__mesa__mesas_unidas',
        'venta__asignaciones_mesa__mesa__mesa_principal',
    ).order_by('-fecha_preparado')[:10]

    preparados_sig = []
    for p in preparados:
        asig = p.venta.asignaciones_mesa.filter(estado='ACTIVA').first()
        mesa_str = f"MESA {asig.mesa.codigo_grupo}" if asig else "Retiro en Barra"
        preparados_sig.append(f"{p.id_pedido}:{mesa_str}")

    hace_2h = timezone.now() - timedelta(hours=2)
    cancelados_qs = Pedido.objects.filter(
        fecha_registro__gte=hace_2h
    ).filter(
        Q(estado='CANCELADO') | Q(venta__estado__in=['ANULADA', 'FUGA'])
    ).select_related('venta').prefetch_related(
        'venta__asignaciones_mesa__mesa'
    ).order_by('-id_pedido')[:25]

    cancelados_recientes = []
    for p in cancelados_qs:
        asig = p.venta.asignaciones_mesa.order_by('-fecha_asignacion').first()
        mesa_txt = f"MESA {asig.mesa.numero_mesa}" if asig else "Retiro en Barra"
        motivo_txt = p.motivo_cancelacion or p.venta.motivo_incidencia or 'Cancelada o anulada'
        cancelados_recientes.append({
            'id_pedido': p.id_pedido,
            'mesa': mesa_txt,
            'motivo': motivo_txt,
        })

    return JsonResponse({
        'pedidos': resultado,
        'preparados_sig': preparados_sig,
        'cancelados_recientes': cancelados_recientes,
    })
