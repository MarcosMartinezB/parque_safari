"""
Pruebas funcionales de Catálogo, Puntos de Venta, Menús por Local y Validaciones de Mantenedores.
Cubre Requerimientos 2, 5 y 8 (RN-07).
"""
import pytest
from decimal import Decimal
from django.urls import reverse
from catalogo.models import PuntoVenta, Producto, ItemMenu
from auditoria.models import RegistroAuditoria


@pytest.mark.django_db
class TestCatalogoYMenus:
    def test_crear_y_modificar_precio_producto_auditado(self, admin_client):
        # Precio inválido (0 o negativo) debe ser rechazado
        admin_client.post(reverse('gestion_productos'), {
            'action': 'crear',
            'nombre': 'Producto Gratis Error',
            'tipo_producto': 'TERMINADO',
            'precio': '0',
        })
        assert not Producto.objects.filter(nombre='Producto Gratis Error').exists()

        # Producto válido
        admin_client.post(reverse('gestion_productos'), {
            'action': 'crear',
            'nombre': 'Helado Safari Artesanal',
            'tipo_producto': 'TERMINADO',
            'precio': '3500',
            'descripcion': 'Barquillo doble',
        })
        prod = Producto.objects.get(nombre='Helado Safari Artesanal')
        assert prod.precio == Decimal('3500.00')

        # Modificar precio registra auditoría (RN-07)
        admin_client.post(reverse('gestion_productos'), {
            'action': 'editar_precio',
            'producto_id': prod.id_producto,
            'precio': '4000',
        })
        prod.refresh_from_db()
        assert prod.precio == Decimal('4000.00')
        assert RegistroAuditoria.objects.filter(accion='MODIFICAR_PRECIO_CATALOGO', id_registro_afectado=prod.id_producto).exists()

    def test_gestion_puntos_venta_req2(self, admin_client):
        # Nombre demasiado corto rechazado
        admin_client.post(reverse('gestion_puntos_venta'), {
            'action': 'crear',
            'nombre': 'AB',
            'ubicacion': 'Sector Norte',
        })
        assert not PuntoVenta.objects.filter(nombre='AB').exists()

        # Punto de venta válido
        admin_client.post(reverse('gestion_puntos_venta'), {
            'action': 'crear',
            'nombre': 'Heladería Safari Norte',
            'ubicacion': 'Sector Leones',
        })
        pv = PuntoVenta.objects.get(nombre='Heladería Safari Norte')
        assert pv.activo is True

    def test_gestion_menus_habilitar_deshabilitar_en_local_req5(self, admin_client, punto_venta, productos_catalogo):
        prod = productos_catalogo['lomito']
        # Deshabilitar producto en el menú del local
        resp = admin_client.post(reverse('gestion_menus'), {
            'action': 'toggle_item',
            'pv_id': punto_venta.id_punto_venta,
            'producto_id': prod.id_producto,
        })
        assert resp.status_code == 302
        item = ItemMenu.objects.get(menu=productos_catalogo['menu'], producto=prod)
        assert item.activo is False

        # La vista debe reflejar correctamente el estado DESHABILITADO
        page = admin_client.get(reverse('gestion_menus') + f'?pv={punto_venta.id_punto_venta}')
        assert page.status_code == 200
        assert 'DESHABILITADO' in page.content.decode('utf-8')

        # Actualizar orden/posición válido y rechazar rango inválido
        admin_client.post(reverse('gestion_menus'), {
            'action': 'actualizar_orden',
            'pv_id': punto_venta.id_punto_venta,
            'producto_id': productos_catalogo['bebida'].id_producto,
            'orden': '5',
        })
        item_bebida = ItemMenu.objects.get(menu=productos_catalogo['menu'], producto=productos_catalogo['bebida'])
        assert item_bebida.orden == 5

        admin_client.post(reverse('gestion_menus'), {
            'action': 'actualizar_orden',
            'pv_id': punto_venta.id_punto_venta,
            'producto_id': productos_catalogo['bebida'].id_producto,
            'orden': '0',
        })
        item_bebida.refresh_from_db()
        assert item_bebida.orden == 5
