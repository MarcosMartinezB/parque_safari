"""
Pruebas funcionales de Jornada Diaria, Caja Individual, Movimientos y Arqueo/Cierre.
Cubre Requerimientos 3 y 4 (RN-02, RN-03, RN-04).
"""
import pytest
from decimal import Decimal
from django.urls import reverse
from caja.models import Jornada, Caja, MovimientoCaja


@pytest.mark.django_db
class TestJornadaYCaja:
    def test_abrir_jornada_unica_por_local_rn02(self, cajero_client, punto_venta):
        resp = cajero_client.post(reverse('abrir_jornada'), {'punto_venta_id': punto_venta.id_punto_venta})
        assert resp.status_code == 302
        assert Jornada.objects.filter(punto_venta=punto_venta, estado='ABIERTA').count() == 1

        # Intentar abrir segunda jornada simultánea debe rechazarse
        cajero_client.post(reverse('abrir_jornada'), {'punto_venta_id': punto_venta.id_punto_venta})
        assert Jornada.objects.filter(punto_venta=punto_venta, estado='ABIERTA').count() == 1

    def test_abrir_caja_y_validar_monto_negativo(self, cajero_client, jornada_abierta):
        # Monto negativo rechazado
        cajero_client.post(reverse('abrir_caja'), {
            'jornada_id': jornada_abierta.id_jornada,
            'monto_inicial': '-5000',
        })
        assert not Caja.objects.filter(jornada=jornada_abierta, estado='ABIERTA').exists()

        # Monto válido aceptado
        resp = cajero_client.post(reverse('abrir_caja'), {
            'jornada_id': jornada_abierta.id_jornada,
            'monto_inicial': '50000',
        })
        assert resp.status_code == 302
        caja = Caja.objects.get(jornada=jornada_abierta, estado='ABIERTA')
        assert caja.monto_inicial == Decimal('50000.00')

    def test_movimientos_manuales_ingreso_egreso_y_validaciones(self, cajero_client, caja_abierta):
        # Motivo muy corto debe rechazarse
        cajero_client.post(reverse('registrar_movimiento'), {
            'caja_id': caja_abierta.id_caja,
            'tipo_movimiento': 'INGRESO',
            'monto': '5000',
            'motivo': 'abc',
        })
        assert MovimientoCaja.objects.filter(caja=caja_abierta).count() == 0

        # Ingreso válido
        cajero_client.post(reverse('registrar_movimiento'), {
            'caja_id': caja_abierta.id_caja,
            'tipo_movimiento': 'INGRESO',
            'monto': '10000',
            'motivo': 'Sencillo entregado por tesorería',
        })
        # Egreso válido
        cajero_client.post(reverse('registrar_movimiento'), {
            'caja_id': caja_abierta.id_caja,
            'tipo_movimiento': 'EGRESO',
            'monto': '4000',
            'motivo': 'Compra menor de hielo',
        })
        assert MovimientoCaja.objects.filter(caja=caja_abierta).count() == 2
        # Esperado: 50000 + 10000 - 4000 = 56000
        assert caja_abierta.calcular_monto_esperado() == Decimal('56000.00')

    def test_cierre_caja_calcula_diferencia_y_bloquea_cierre_jornada_con_caja_abierta(
        self, admin_client, cajero_client, jornada_abierta, caja_abierta
    ):
        # No se puede cerrar jornada mientras exista caja abierta (RN-03)
        admin_client.post(reverse('cerrar_jornada'), {
            'jornada_id': jornada_abierta.id_jornada,
            'confirmacion_cierre': 'CERRAR',
        })
        jornada_abierta.refresh_from_db()
        assert jornada_abierta.estado == 'ABIERTA'

        # Cerrar caja con descuadre de -1000
        cajero_client.post(reverse('cerrar_caja'), {
            'caja_id': caja_abierta.id_caja,
            'monto_real': '49000',
        })
        caja_abierta.refresh_from_db()
        assert caja_abierta.estado == 'CERRADA'
        assert caja_abierta.monto_final_esperado == Decimal('50000.00')
        assert caja_abierta.diferencia == Decimal('-1000.00')

        # Sin confirmación escrita 'CERRAR' el cierre es rechazado (doble validación)
        admin_client.post(reverse('cerrar_jornada'), {'jornada_id': jornada_abierta.id_jornada})
        jornada_abierta.refresh_from_db()
        assert jornada_abierta.estado == 'ABIERTA'

        # Con confirmación escrita 'CERRAR' el administrador cierra la jornada
        admin_client.post(reverse('cerrar_jornada'), {
            'jornada_id': jornada_abierta.id_jornada,
            'confirmacion_cierre': 'CERRAR',
        })
        jornada_abierta.refresh_from_db()
        assert jornada_abierta.estado == 'CERRADA'

    def test_apertura_global_todos_puntos_venta_y_admin_sin_superuser(self, roles, punto_venta):
        from django.test import Client
        from usuarios.models import Usuario
        from catalogo.models import PuntoVenta

        pv2 = PuntoVenta.objects.create(nombre='Heladería Safari', ubicacion='Laguna', activo=True)
        pv3 = PuntoVenta.objects.create(nombre='Punto Peluches & Souvenirs', ubicacion='Salida', activo=True)

        cajero_otro = Usuario.objects.create_user(
            username='cajero_heladeria',
            password='Password123!',
            nombre_completo='Valeria Heladería',
            rol=roles['cajero'],
            punto_venta=pv2,
            activo=True,
        )
        cajero_tercero = Usuario.objects.create_user(
            username='cajero_souvenirs',
            password='Password123!',
            nombre_completo='Diego Souvenirs',
            rol=roles['cajero'],
            punto_venta=pv3,
            activo=True,
        )
        admin_web = Usuario.objects.create_user(
            username='admin_web_no_super',
            password='Password123!',
            nombre_completo='Admin Web',
            rol=roles['admin'],
            punto_venta=None,
            activo=True,
        )

        # Primer cajero (de Heladería) abre jornada -> debe abrir en los 3 locales
        c2 = Client()
        c2.force_login(cajero_otro)
        resp = c2.post(reverse('abrir_jornada'), {'punto_venta_id': pv2.id_punto_venta})
        assert resp.status_code == 302
        assert Jornada.objects.filter(estado='ABIERTA').count() == 3

        # Otro cajero (de Souvenirs) trabaja directamente sobre la jornada activa abriendo su caja
        c3 = Client()
        c3.force_login(cajero_tercero)
        j3 = Jornada.objects.get(punto_venta=pv3, estado='ABIERTA')
        c3.post(reverse('abrir_caja'), {'jornada_id': j3.id_jornada, 'monto_inicial': '30000'})
        assert Caja.objects.filter(jornada=j3, usuario=cajero_tercero, estado='ABIERTA').exists()

        # Admin web sin is_superuser ni punto_venta accede a caja_panel y pos_venta
        c_adm = Client()
        c_adm.force_login(admin_web)
        assert c_adm.get(reverse('caja_panel')).status_code == 200
        # No puede cerrar jornada global mientras exista caja abierta en Souvenirs
        c_adm.post(reverse('cerrar_jornada'), {
            'jornada_id': j3.id_jornada,
            'confirmacion_cierre': 'CERRAR',
        })
        assert Jornada.objects.filter(estado='ABIERTA').count() == 3

        # Tras cerrar la caja de Souvenirs, Admin cierra todas las jornadas globales con confirmación
        caja3 = Caja.objects.get(jornada=j3, usuario=cajero_tercero, estado='ABIERTA')
        c3.post(reverse('cerrar_caja'), {'caja_id': caja3.id_caja, 'monto_real': '30000'})
        c_adm.post(reverse('cerrar_jornada'), {
            'jornada_id': j3.id_jornada,
            'confirmacion_cierre': 'CERRAR',
        })
        assert Jornada.objects.filter(estado='ABIERTA').count() == 0
