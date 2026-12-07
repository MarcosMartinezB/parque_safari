"""
Pruebas funcionales de Cocina KDS, Salón, Reasignación y Liberación de Mesas.
Cubre Requerimientos 6, 7, 13, 15 y 17.
"""
import json
import pytest
from django.urls import reverse
from cocina.models import Pedido
from mesas.models import Mesa, AsignacionMesa


@pytest.mark.django_db
class TestCocinaYMesas:
    def _crear_venta_cocina_en_mesa(self, cajero_client, caja_abierta, productos_catalogo, mesa):
        payload = {
            'caja_id': caja_abierta.id_caja,
            'medio_pago': 'EFECTIVO',
            'modalidad_atencion': 'CON_MESA',
            'mesa_id': mesa.id_mesa,
            'items': [{'producto_id': productos_catalogo['lomito'].id_producto, 'cantidad': 1, 'observacion': 'Bien cocido'}],
        }
        resp = cajero_client.post(reverse('confirmar_venta'), data=json.dumps(payload), content_type='application/json')
        assert resp.status_code == 200
        return resp.json()['venta_id']

    def test_flujo_completo_cocina_y_entrega_libera_mesa(
        self, cajero_client, cocinero_client, mesero_client, caja_abierta, productos_catalogo, mesas_restaurante
    ):
        mesa_a1 = mesas_restaurante['A1']
        venta_id = self._crear_venta_cocina_en_mesa(cajero_client, caja_abierta, productos_catalogo, mesa_a1)
        pedido = Pedido.objects.get(venta_id=venta_id)

        # Monitor cocina muestra el pedido pendiente y API JSON lo retorna
        assert cocinero_client.get(reverse('cocina_panel')).status_code == 200
        api_resp = cocinero_client.get(reverse('api_pedidos_pendientes'))
        assert api_resp.status_code == 200
        assert len(api_resp.json()['pedidos']) == 1

        # Mesero no puede entregar pedido si aún está PENDIENTE
        mesero_client.post(reverse('marcar_entregado', args=[pedido.id_pedido]))
        pedido.refresh_from_db()
        assert pedido.estado == 'PENDIENTE'

        # Cocinero marca PREPARADO
        r_prep = cocinero_client.post(reverse('marcar_preparado', args=[pedido.id_pedido]))
        assert r_prep.status_code == 302
        pedido.refresh_from_db()
        assert pedido.estado == 'PREPARADO'
        assert pedido.fecha_preparado is not None

        # Mesero marca ENTREGADO -> mesa permanece ocupada hasta que el cliente se retira
        r_ent = mesero_client.post(reverse('marcar_entregado', args=[pedido.id_pedido]))
        assert r_ent.status_code == 302
        pedido.refresh_from_db()
        assert pedido.estado == 'ENTREGADO'
        assert pedido.fecha_entrega is not None
        assert mesa_a1.esta_ocupada is True

        # Al retirarse los clientes, el mesero libera la mesa manualmente (Req. 17)
        r_lib = mesero_client.post(reverse('liberar_mesa_manual', args=[mesa_a1.id_mesa]))
        assert r_lib.status_code == 302
        assert mesa_a1.esta_ocupada is False

    def test_reasignacion_de_mesa_req7(
        self, cajero_client, mesero_client, caja_abierta, productos_catalogo, mesas_restaurante
    ):
        mesa_a1 = mesas_restaurante['A1']
        mesa_a2 = mesas_restaurante['A2']
        venta_id = self._crear_venta_cocina_en_mesa(cajero_client, caja_abierta, productos_catalogo, mesa_a1)
        asig = AsignacionMesa.objects.get(venta_id=venta_id, estado='ACTIVA')

        resp = mesero_client.post(reverse('reasignar_mesa'), {
            'asignacion_id': asig.id_asignacion,
            'nueva_mesa_id': mesa_a2.id_mesa,
        })
        assert resp.status_code == 302
        assert mesa_a1.esta_ocupada is False
        assert mesa_a2.esta_ocupada is True

    def test_liberar_mesa_manual_req17(
        self, cajero_client, mesero_client, caja_abierta, productos_catalogo, mesas_restaurante
    ):
        mesa_a1 = mesas_restaurante['A1']
        self._crear_venta_cocina_en_mesa(cajero_client, caja_abierta, productos_catalogo, mesa_a1)
        assert mesa_a1.esta_ocupada is True

        resp = mesero_client.post(reverse('liberar_mesa_manual', args=[mesa_a1.id_mesa]))
        assert resp.status_code == 302
        assert mesa_a1.esta_ocupada is False

    def test_gestion_mesas_alta_afluencia_y_validacion_codigo_req6(self, admin_client, mesas_restaurante):
        # Habilitar serie F completa para alta afluencia
        admin_client.post(reverse('gestion_mesas'), {
            'action': 'toggle_serie',
            'serie': 'F',
            'habilitar': '1',
        })
        mesas_restaurante['F1'].refresh_from_db()
        assert mesas_restaurante['F1'].activa is True

        # Crear mesa con código inválido (fuera de series A-H o 1-7) debe rechazarse
        for codigo_invalido in ('Z99', 'A8', 'H0'):
            admin_client.post(reverse('gestion_mesas'), {
                'action': 'crear_mesa',
                'numero_mesa': codigo_invalido,
                'capacidad': '4',
            })
            assert not Mesa.objects.filter(numero_mesa=codigo_invalido).exists()

        # Crear mesa válida B5
        admin_client.post(reverse('gestion_mesas'), {
            'action': 'crear_mesa',
            'numero_mesa': 'B5',
            'capacidad': '6',
        })
        assert Mesa.objects.filter(numero_mesa='B5', capacidad=6).exists()

    def test_mesero_panel_oculta_mesas_inactivas_y_admin_prioriza_restaurante(
        self, admin_client, mesero_client, punto_venta, mesas_restaurante
    ):
        from catalogo.models import PuntoVenta
        PuntoVenta.objects.create(nombre='Heladería Safari', ubicacion='Laguna', activo=True)

        # Mesero solo ve mesas activas (A1, A2), no ve F1 inactiva (verifica contexto y opciones para evitar falsos positivos con token CSRF)
        resp_mesero = mesero_client.get(reverse('mesero_panel'))
        html_mesero = resp_mesero.content.decode('utf-8')
        assert 'Mesa A1' in html_mesero
        assert 'Mesa F1' not in html_mesero
        assert 'F1 (6p)' not in html_mesero

        # gestion_mesas prioriza Restaurante Principal aunque Heladería Safari exista alfabéticamente antes
        html_gestion = admin_client.get(reverse('gestion_mesas')).content.decode('utf-8')
        assert 'A1' in html_gestion

    def test_unificar_y_separar_mesas_en_salon_y_pos(
        self, cajero_client, cocinero_client, mesero_client, caja_abierta, productos_catalogo, mesas_restaurante
    ):
        from comprobantes.models import Comprobante
        mesa_a1 = mesas_restaurante['A1']
        mesa_a2 = mesas_restaurante['A2']

        # 1. Unificar A1 + A2 desde el panel de salón
        r_uni = mesero_client.post(reverse('unificar_mesas'), {
            'mesa_principal_id': mesa_a1.id_mesa,
            'mesas_secundarias': [mesa_a2.id_mesa],
        })
        assert r_uni.status_code == 302
        mesa_a1.refresh_from_db()
        mesa_a2.refresh_from_db()
        assert mesa_a2.mesa_principal_id == mesa_a1.id_mesa
        assert mesa_a1.codigo_grupo == 'A1 + A2'
        assert mesa_a1.capacidad_total == mesa_a1.capacidad + mesa_a2.capacidad

        # 2. Separar A2 manualmente y luego unificar desde el POS en una venta
        r_sep = mesero_client.post(reverse('separar_mesas', args=[mesa_a1.id_mesa]))
        assert r_sep.status_code == 302
        mesa_a2.refresh_from_db()
        assert mesa_a2.mesa_principal_id is None

        payload = {
            'caja_id': caja_abierta.id_caja,
            'medio_pago': 'EFECTIVO',
            'modalidad_atencion': 'CON_MESA',
            'mesa_id': mesa_a1.id_mesa,
            'mesas_extra_ids': [mesa_a2.id_mesa],
            'items': [{'producto_id': productos_catalogo['lomito'].id_producto, 'cantidad': 2, 'observacion': 'Grupo familiar'}],
        }
        r_venta = cajero_client.post(reverse('confirmar_venta'), data=json.dumps(payload), content_type='application/json')
        assert r_venta.status_code == 200
        venta_id = r_venta.json()['venta_id']

        mesa_a1.refresh_from_db()
        mesa_a2.refresh_from_db()
        assert mesa_a1.esta_ocupada is True
        assert mesa_a2.esta_ocupada is True

        # No se puede unir A2 (ya ocupada/secundaria) a otra mesa
        mesa_f1 = mesas_restaurante['F1']
        mesa_f1.activa = True
        mesa_f1.save()
        mesero_client.post(reverse('unificar_mesas'), {
            'mesa_principal_id': mesa_f1.id_mesa,
            'mesas_secundarias': [mesa_a2.id_mesa],
        })
        mesa_a2.refresh_from_db()
        assert mesa_a2.mesa_principal_id == mesa_a1.id_mesa

        # Comprobante y API de cocina muestran el grupo A1 + A2
        comp_id = r_venta.json()['comprobante_id']
        comp = Comprobante.objects.get(id_comprobante=comp_id)
        assert comp.contenido_original['orden'] == 'Mesa A1 + A2'
        api_cocina = cocinero_client.get(reverse('api_pedidos_pendientes')).json()
        assert api_cocina['pedidos'][0]['mesa'] == 'MESA A1 + A2'

        # 3. Al entregar el pedido la mesa sigue ocupada; al liberar manualmente se libera y separa el grupo
        pedido = Pedido.objects.get(venta_id=venta_id)
        cocinero_client.post(reverse('marcar_preparado', args=[pedido.id_pedido]))
        mesero_client.post(reverse('marcar_entregado', args=[pedido.id_pedido]))
        mesa_a1.refresh_from_db()
        mesa_a2.refresh_from_db()
        assert mesa_a1.esta_ocupada is True
        assert mesa_a2.esta_ocupada is True

        mesero_client.post(reverse('liberar_mesa_manual', args=[mesa_a1.id_mesa]))
        mesa_a1.refresh_from_db()
        mesa_a2.refresh_from_db()
        assert mesa_a1.esta_ocupada is False
        assert mesa_a2.esta_ocupada is False
        assert mesa_a2.mesa_principal_id is None
