"""
Pruebas funcionales del Terminal POS, Ventas Atómicas (ACID), Precios por Convenio,
Consumo Interno ("Fiado") y generación de los 3 Comprobantes.
Cubre Requerimientos 8, 9, 10, 11, 12, 13 y 14.
"""
import json
import pytest
from decimal import Decimal
from django.urls import reverse
from ventas.models import Venta, DetalleVenta
from cocina.models import Pedido
from mesas.models import AsignacionMesa
from comprobantes.models import Comprobante


@pytest.mark.django_db
class TestPOSVentasYComprobantes:
    def test_pos_exige_caja_abierta(self, cajero_client, jornada_abierta):
        resp = cajero_client.get(reverse('pos_venta'))
        assert resp.status_code == 302
        assert resp.url == reverse('caja_panel')

    def test_pos_carga_catalogo_con_caja_abierta(self, cajero_client, caja_abierta, productos_catalogo):
        resp = cajero_client.get(reverse('pos_venta'))
        assert resp.status_code == 200
        html = resp.content.decode('utf-8')
        assert 'Lomito Safari Completo' in html
        assert 'Bebida 500ml' in html

    def test_venta_mixta_con_mesa_genera_3_comprobantes_y_pedido_cocina(
        self, cajero_client, caja_abierta, productos_catalogo, mesas_restaurante
    ):
        payload = {
            'caja_id': caja_abierta.id_caja,
            'medio_pago': 'EFECTIVO',
            'modalidad_atencion': 'CON_MESA',
            'mesa_id': mesas_restaurante['A1'].id_mesa,
            'items': [
                {
                    'producto_id': productos_catalogo['lomito'].id_producto,
                    'cantidad': 2,
                    'observacion': 'Sin mayonesa',
                },
                {
                    'producto_id': productos_catalogo['bebida'].id_producto,
                    'cantidad': 1,
                    'observacion': '',
                },
            ],
        }
        resp = cajero_client.post(
            reverse('confirmar_venta'),
            data=json.dumps(payload),
            content_type='application/json',
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data['status'] == 'success'
        assert Decimal(str(data['total'])) == Decimal('16800.00')

        venta = Venta.objects.get(id_venta=data['venta_id'])
        # 3 comprobantes: Boleta Interna, Cocina y Barra (Req. 10 y 11)
        tipos = set(Comprobante.objects.filter(venta=venta).values_list('tipo_comprobante', flat=True))
        assert tipos == {'BOLETA_INTERNA', 'COCINA', 'PEDIDO_PAGADO'}

        # Pedido de cocina generado automáticamente en estado PENDIENTE
        pedido = Pedido.objects.get(venta=venta)
        assert pedido.estado == 'PENDIENTE'
        assert pedido.items_cocina.count() == 1
        assert pedido.items_cocina.first().observacion == 'Sin mayonesa'

        # Mesa A1 queda ocupada
        assert mesas_restaurante['A1'].esta_ocupada is True
        assert AsignacionMesa.objects.filter(venta=venta, estado='ACTIVA').exists()

        # Verificar vista de los 3 comprobantes térmicos
        for comp in Comprobante.objects.filter(venta=venta):
            r_comp = cajero_client.get(reverse('ver_comprobante', args=[comp.id_comprobante]))
            assert r_comp.status_code == 200

    def test_precio_especial_convenio_req9(self, cajero_client, caja_abierta, productos_catalogo):
        payload = {
            'caja_id': caja_abierta.id_caja,
            'medio_pago': 'DEBITO',
            'modalidad_atencion': 'VENTA_RAPIDA',
            'items': [
                {
                    'producto_id': productos_catalogo['lomito'].id_producto,
                    'cantidad': 1,
                    'precio_custom': '6000',
                    'observacion': 'Convenio empresa',
                }
            ],
        }
        resp = cajero_client.post(
            reverse('confirmar_venta'),
            data=json.dumps(payload),
            content_type='application/json',
        )
        assert resp.status_code == 200
        detalle = DetalleVenta.objects.last()
        assert detalle.precio_original == Decimal('7500.00')
        assert detalle.precio_aplicado == Decimal('6000.00')
        assert detalle.subtotal == Decimal('6000.00')

        # Verificar descuento real reflejado en la boleta interna (Req. 9)
        comp_id = resp.json()['comprobante_id']
        r_comp = cajero_client.get(reverse('ver_comprobante', args=[comp_id]))
        assert r_comp.status_code == 200
        assert '$1500' in r_comp.content.decode('utf-8')

    def test_pos_no_filtra_catalogo_global_si_menu_local_vacio(self, roles, productos_catalogo):
        from django.test import Client
        from usuarios.models import Usuario
        from catalogo.models import PuntoVenta, Menu
        from caja.models import Jornada, Caja

        pv_sin_menu = PuntoVenta.objects.create(nombre='Local Vacío', ubicacion='Norte', activo=True)
        Menu.objects.create(punto_venta=pv_sin_menu, nombre='Carta Vacía', activo=True)
        cajero_vacio = Usuario.objects.create_user(
            username='cajero_menu_vacio',
            password='Password123!',
            nombre_completo='Cajero Local Vacío',
            rol=roles['cajero'],
            punto_venta=pv_sin_menu,
            activo=True,
        )
        j = Jornada.objects.create(punto_venta=pv_sin_menu, usuario_apertura=cajero_vacio, estado='ABIERTA')
        Caja.objects.create(jornada=j, punto_venta=pv_sin_menu, usuario=cajero_vacio, monto_inicial=Decimal('10000.00'), estado='ABIERTA')

        cli = Client()
        cli.force_login(cajero_vacio)
        resp = cli.get(reverse('pos_venta'))
        assert resp.status_code == 200
        html = resp.content.decode('utf-8')
        assert 'Lomito Safari Completo' not in html
        assert 'No hay productos activos disponibles' in html

    def test_consumo_interno_fiado_req12(self, cajero_client, admin_client, caja_abierta, productos_catalogo, usuarios_sistema):
        # Sin trabajador debe fallar con HTTP 400
        bad_payload = {
            'caja_id': caja_abierta.id_caja,
            'medio_pago': 'CONSUMO_INTERNO',
            'modalidad_atencion': 'VENTA_RAPIDA',
            'items': [{'producto_id': productos_catalogo['bebida'].id_producto, 'cantidad': 1}],
        }
        resp_bad = cajero_client.post(
            reverse('confirmar_venta'),
            data=json.dumps(bad_payload),
            content_type='application/json',
        )
        assert resp_bad.status_code == 400

        # Con trabajador válido debe registrarse y aparecer en panel de consumos internos
        ok_payload = {
            'caja_id': caja_abierta.id_caja,
            'medio_pago': 'CONSUMO_INTERNO',
            'modalidad_atencion': 'VENTA_RAPIDA',
            'trabajador_id': usuarios_sistema['mesero'].id_usuario,
            'items': [{'producto_id': productos_catalogo['bebida'].id_producto, 'cantidad': 2}],
        }
        resp_ok = cajero_client.post(
            reverse('confirmar_venta'),
            data=json.dumps(ok_payload),
            content_type='application/json',
        )
        assert resp_ok.status_code == 200
        venta = Venta.objects.get(id_venta=resp_ok.json()['venta_id'])
        assert venta.usuario_consumidor == usuarios_sistema['mesero']

        r_panel = admin_client.get(reverse('consumos_internos_panel'))
        assert r_panel.status_code == 200
        assert 'María Mesera' in r_panel.content.decode('utf-8')

    def test_venta_carrito_vacio_y_precio_negativo_rechazados(self, cajero_client, caja_abierta, productos_catalogo):
        # Carrito vacío
        r1 = cajero_client.post(
            reverse('confirmar_venta'),
            data=json.dumps({'caja_id': caja_abierta.id_caja, 'medio_pago': 'EFECTIVO', 'items': []}),
            content_type='application/json',
        )
        assert r1.status_code == 400

        # Precio especial negativo
        r2 = cajero_client.post(
            reverse('confirmar_venta'),
            data=json.dumps({
                'caja_id': caja_abierta.id_caja,
                'medio_pago': 'EFECTIVO',
                'items': [{'producto_id': productos_catalogo['bebida'].id_producto, 'cantidad': 1, 'precio_custom': '-100'}],
            }),
            content_type='application/json',
        )
        assert r2.status_code == 400
