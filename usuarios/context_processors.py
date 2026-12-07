from caja.models import Jornada, Caja
from catalogo.models import PuntoVenta
from mesas.models import Mesa


def contexto_pos(request):
    """
    Context processor que inyecta en todas las plantillas:
    - punto_venta_activo
    - jornada_activa
    - caja_activa (caja individual abierta del usuario en sesión)
    - rol_usuario
    Permite renderizar de forma consistente la barra superior operativa Full HD.
    """
    if not request.user.is_authenticated:
        return {}

    user = request.user
    pv = getattr(user, 'punto_venta', None)
    rol = getattr(user, 'rol', None)
    nombre_rol = rol.nombre_rol if rol else ('Administrador' if user.is_superuser else 'Sin Rol')

    if not pv and user.tiene_rol('Administrador'):
        pv_id = request.GET.get('pv')
        if pv_id and str(pv_id).isdigit():
            pv = PuntoVenta.objects.filter(id_punto_venta=int(pv_id), activo=True).first()
        if not pv:
            pv = (
                PuntoVenta.objects.filter(activo=True, nombre='Restaurante Principal').first()
                or PuntoVenta.objects.filter(activo=True).order_by('id_punto_venta').first()
            )

    jornada = None
    caja = None
    cajas_abiertas_local = 0

    if pv:
        jornada = Jornada.objects.filter(punto_venta=pv, estado='ABIERTA').first()
        if jornada:
            caja = Caja.objects.filter(jornada=jornada, usuario=user, estado='ABIERTA').first()
            cajas_abiertas_local = Caja.objects.filter(jornada=jornada, estado='ABIERTA').count()

    cajas_abiertas_total = Caja.objects.filter(jornada__estado='ABIERTA', estado='ABIERTA').count()
    tiene_mesas = Mesa.objects.filter(punto_venta=pv, activa=True).exists() if pv else False

    return {
        'pos_punto_venta': pv,
        'pos_jornada': jornada,
        'pos_caja': caja,
        'pos_cajas_abiertas_local': cajas_abiertas_local,
        'pos_cajas_abiertas_total': cajas_abiertas_total,
        'pos_tiene_mesas': tiene_mesas,
        'pos_rol_nombre': nombre_rol,
    }
