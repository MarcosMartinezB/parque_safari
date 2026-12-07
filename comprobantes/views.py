from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.views.decorators.cache import never_cache
from usuarios.decorators import rol_requerido
from .models import Comprobante
from auditoria.models import RegistroAuditoria


def _tipos_comprobante_permitidos(user):
    """Menor privilegio por rol (RBAC): define los tickets que puede visualizar cada perfil."""
    if user.is_superuser or (user.rol and user.rol.nombre_rol in ('Administrador', 'Cajero')):
        return ('BOLETA_INTERNA', 'PEDIDO_PAGADO', 'COCINA')
    if user.rol and user.rol.nombre_rol == 'Mesero':
        return ('COCINA', 'PEDIDO_PAGADO')
    if user.rol and user.rol.nombre_rol == 'Cocinero':
        return ('COCINA',)
    return ()


@login_required
@rol_requerido('Administrador', 'Cajero', 'Mesero', 'Cocinero')
@never_cache
def ver_comprobante(request, comprobante_id):
    """
    Requerimientos 10 y 11: Emisión y gestión de los 3 puntos de impresión:
    1. Boleta Interna / Comprobante de venta (Cliente) -> Administrador / Cajero
    2. Ticket de Retiro en Barra (Bebidas, snacks, tickets de juegos) -> Admin / Cajero / Mesero
    3. Comanda de Cocina (Elaboración propia) -> Admin / Cajero / Mesero / Cocinero
    """
    comprobante = get_object_or_404(Comprobante, id_comprobante=comprobante_id)
    tipos_permitidos = _tipos_comprobante_permitidos(request.user)
    if comprobante.tipo_comprobante not in tipos_permitidos:
        raise PermissionDenied(
            f'Tu perfil no tiene autorización para visualizar comprobantes de tipo {comprobante.get_tipo_comprobante_display()}.'
        )

    venta = comprobante.venta

    # Mostrar únicamente los documentos autorizados para el perfil en sesión
    todos_comprobantes = Comprobante.objects.filter(
        venta=venta,
        tipo_comprobante__in=tipos_permitidos
    ).order_by('id_comprobante')

    # Si se solicita reimpresión (solo perfiles de caja/administración)
    if request.GET.get('reimprimir') == '1':
        if not request.user.tiene_rol('Administrador', 'Cajero'):
            raise PermissionDenied('Solo Cajero o Administrador pueden registrar reimpresiones.')
        comprobante.cantidad_impresiones += 1
        comprobante.save()
        RegistroAuditoria.objects.create(
            usuario=request.user,
            tabla_afectada='comprobante',
            id_registro_afectado=comprobante.id_comprobante,
            accion='REIMPRIMIR_COMPROBANTE',
            datos_nuevos={'folio': comprobante.folio, 'impresiones': comprobante.cantidad_impresiones}
        )

    datos = comprobante.contenido_original

    return render(request, 'comprobantes/ticket_print.html', {
        'comprobante': comprobante,
        'venta': venta,
        'todos_comprobantes': todos_comprobantes,
        'datos': datos,
        'tipo': comprobante.tipo_comprobante,
        'es_reimpresion': comprobante.cantidad_impresiones > 1,
    })
