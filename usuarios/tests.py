from decimal import Decimal
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from usuarios.models import Rol, Usuario
from catalogo.models import PuntoVenta, Producto, Menu, ItemMenu
from caja.models import Jornada, Caja, MovimientoCaja
from ventas.models import Venta, DetalleVenta
from cocina.models import Pedido
from mesas.models import Mesa, AsignacionMesa
from comprobantes.models import Comprobante

class ParqueSafariPlanDePruebasTestCase(TestCase):
    """
    Casos de prueba para verificar las 18 Necesidades del Negocio de Parque Safari.
    """

    def setUp(self):
        # Roles
        self.rol_admin = Rol.objects.create(nombre_rol='Administrador', descripcion='Admin')
        self.rol_cajero = Rol.objects.create(nombre_rol='Cajero', descripcion='Cajero')
        self.rol_mesero = Rol.objects.create(nombre_rol='Mesero', descripcion='Mesero')
        self.rol_cocinero = Rol.objects.create(nombre_rol='Cocinero', descripcion='Cocinero')

        # Local
        self.pv = PuntoVenta.objects.create(nombre='Restaurante Principal', ubicacion='Central', activo=True)

        # Usuarios
        self.admin = Usuario.objects.create_superuser(
            username='admin_test',
            password='Password123!',
            nombre_completo='Admin Test'
        )
        self.cajero = Usuario.objects.create_user(
            username='cajero_test',
            password='Password123!',
            nombre_completo='Carlos Test',
            rol=self.rol_cajero,
            punto_venta=self.pv,
            activo=True
        )
        self.cocinero = Usuario.objects.create_user(
            username='cocinero_test',
            password='Password123!',
            nombre_completo='Gonzalo Cocina',
            rol=self.rol_cocinero,
            punto_venta=self.pv,
            activo=True
        )
        self.mesero = Usuario.objects.create_user(
            username='mesero_test',
            password='Password123!',
            nombre_completo='Matías Mesero',
            rol=self.rol_mesero,
            punto_venta=self.pv,
            activo=True
        )

        # Productos
        self.prod_hamburguesa = Producto.objects.create(
            nombre='Hamburguesa Safari',
            tipo_producto='ELABORACION_PROPIA',
            precio=Decimal('8500.00'),
            activo=True
        )
        self.prod_bebida = Producto.objects.create(
            nombre='Bebida 350cc',
            tipo_producto='TERMINADO',
            precio=Decimal('2000.00'),
            activo=True
        )

        # Mesas
        self.mesa_a1 = Mesa.objects.create(punto_venta=self.pv, numero_mesa='A1', capacidad=4, activa=True)
        self.mesa_b2 = Mesa.objects.create(punto_venta=self.pv, numero_mesa='B2', capacidad=4, activa=True)

        self.client = Client()

    def test_01_iniciar_sesion_rn01(self):
        """Req 1: Autenticar credenciales y validar cuenta activa (RN-01)"""
        res = self.client.post(reverse('login'), {'username': 'cajero_test', 'password': 'Password123!'})
        self.assertEqual(res.status_code, 302)

        self.cajero.activo = False
        self.cajero.save()
        res_inactivo = self.client.post(reverse('login'), {'username': 'cajero_test', 'password': 'Password123!'})
        self.assertEqual(res_inactivo.status_code, 200)

    def test_02_obtener_menu_catalogo(self):
        """Req 5: Configurar y filtrar productos activos del menú de cada local"""
        menu = Menu.objects.create(punto_venta=self.pv, nombre='Menú Almuerzo', activo=True)
        ItemMenu.objects.create(menu=menu, producto=self.prod_hamburguesa, orden=1, activo=True)

        items_activos = ItemMenu.objects.filter(menu=menu, activo=True)
        self.assertEqual(items_activos.count(), 1)
        self.assertEqual(items_activos.first().producto.nombre, 'Hamburguesa Safari')

    def test_03_abrir_jornada_rn02(self):
        """Req 3: Apertura única de jornada por local (primer cajero del día)"""
        self.client.login(username='cajero_test', password='Password123!')
        res = self.client.post(reverse('abrir_jornada'), {'punto_venta_id': self.pv.id_punto_venta})
        self.assertEqual(res.status_code, 302)
        self.assertTrue(Jornada.objects.filter(punto_venta=self.pv, estado='ABIERTA').exists())

        # Bloquear segunda jornada simultánea
        self.client.post(reverse('abrir_jornada'), {'punto_venta_id': self.pv.id_punto_venta})
        self.assertEqual(Jornada.objects.filter(punto_venta=self.pv, estado='ABIERTA').count(), 1)

    def test_04_abrir_caja_individual(self):
        """Req 4: Caja chica individual por cajero con fondo inicial y movimientos"""
        jornada = Jornada.objects.create(punto_venta=self.pv, usuario_apertura=self.cajero, estado='ABIERTA')
        self.client.login(username='cajero_test', password='Password123!')
        res = self.client.post(reverse('abrir_caja'), {'jornada_id': jornada.id_jornada, 'monto_inicial': '50000'})
        self.assertEqual(res.status_code, 302)
        caja = Caja.objects.filter(jornada=jornada, usuario=self.cajero, estado='ABIERTA').first()
        self.assertIsNotNone(caja)
        self.assertEqual(caja.monto_inicial, Decimal('50000.00'))

    def test_05_modificacion_precio_en_venta_convenio(self):
        """Req 9: Modificación autorizada de precio durante la venta (convenio empresa)"""
        jornada = Jornada.objects.create(punto_venta=self.pv, usuario_apertura=self.cajero, estado='ABIERTA')
        caja = Caja.objects.create(jornada=jornada, punto_venta=self.pv, usuario=self.cajero, monto_inicial=Decimal('10000'))
        self.client.login(username='cajero_test', password='Password123!')

        # Precio lista de hamburguesa es $8.500, convenio lo deja en $6.800
        payload = {
            'caja_id': caja.id_caja,
            'medio_pago': 'EFECTIVO',
            'modalidad_atencion': 'VENTA_RAPIDA',
            'items': [
                {
                    'producto_id': self.prod_hamburguesa.id_producto,
                    'cantidad': 1,
                    'precio_custom': 6800,
                    'observacion': 'Convenio Codelco 20%'
                }
            ]
        }
        res = self.client.post(reverse('confirmar_venta'), data=payload, content_type='application/json')
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(Decimal(str(data['total'])), Decimal('6800.00'))

        detalle = DetalleVenta.objects.filter(venta_id=data['venta_id']).first()
        self.assertEqual(detalle.precio_original, Decimal('8500.00'))
        self.assertEqual(detalle.precio_aplicado, Decimal('6800.00'))

    def test_06_consumo_interno_personal_fiado(self):
        """Req 12: Registro de productos para trabajadores como cliente interno (Consumo Interno / Fiado)"""
        jornada = Jornada.objects.create(punto_venta=self.pv, usuario_apertura=self.cajero, estado='ABIERTA')
        caja = Caja.objects.create(jornada=jornada, punto_venta=self.pv, usuario=self.cajero, monto_inicial=Decimal('10000'))
        self.client.login(username='cajero_test', password='Password123!')

        payload = {
            'caja_id': caja.id_caja,
            'medio_pago': 'CONSUMO_INTERNO',
            'modalidad_atencion': 'VENTA_RAPIDA',
            'trabajador_id': self.mesero.id_usuario,
            'items': [
                {'producto_id': self.prod_bebida.id_producto, 'cantidad': 2}
            ]
        }
        res = self.client.post(reverse('confirmar_venta'), data=payload, content_type='application/json')
        self.assertEqual(res.status_code, 200)
        data = res.json()
        venta = Venta.objects.get(id_venta=data['venta_id'])
        self.assertEqual(venta.medio_pago, 'CONSUMO_INTERNO')
        self.assertEqual(venta.usuario_consumidor, self.mesero)
        self.assertEqual(venta.total, Decimal('4000.00'))

    def test_07_generacion_de_tres_tickets(self):
        """Req 10 y 11: Generación de los tickets (Boleta cliente, Barra y Cocina)"""
        jornada = Jornada.objects.create(punto_venta=self.pv, usuario_apertura=self.cajero, estado='ABIERTA')
        caja = Caja.objects.create(jornada=jornada, punto_venta=self.pv, usuario=self.cajero)
        self.client.login(username='cajero_test', password='Password123!')

        # Venta combinada: elaboración propia (Hamburguesa) y producto terminado (Bebida)
        payload = {
            'caja_id': caja.id_caja,
            'medio_pago': 'DEBITO',
            'modalidad_atencion': 'VENTA_RAPIDA',
            'items': [
                {'producto_id': self.prod_hamburguesa.id_producto, 'cantidad': 1, 'observacion': 'Sin mayonesa'},
                {'producto_id': self.prod_bebida.id_producto, 'cantidad': 1}
            ]
        }
        res = self.client.post(reverse('confirmar_venta'), data=payload, content_type='application/json')
        self.assertEqual(res.status_code, 200)
        data = res.json()

        # Verificar que se emitieron los comprobantes esperados
        comprobantes = Comprobante.objects.filter(venta_id=data['venta_id'])
        tipos_emitidos = set(comprobantes.values_list('tipo_comprobante', flat=True))

        self.assertIn('BOLETA_INTERNA', tipos_emitidos) # Ticket de venta cliente
        self.assertIn('COCINA', tipos_emitidos)         # Ticket de cocina
        self.assertIn('PEDIDO_PAGADO', tipos_emitidos)  # Ticket de retiro en barra

    def test_08_reasignacion_de_mesas(self):
        """Req 7: Trasladar una venta o pedido desde una mesa hacia otra"""
        jornada = Jornada.objects.create(punto_venta=self.pv, usuario_apertura=self.cajero, estado='ABIERTA')
        caja = Caja.objects.create(jornada=jornada, punto_venta=self.pv, usuario=self.cajero)
        venta = Venta.objects.create(caja=caja, total=Decimal('8500'), medio_pago='EFECTIVO', modalidad_atencion='CON_MESA')
        asig = AsignacionMesa.objects.create(mesa=self.mesa_a1, venta=venta, estado='ACTIVA')

        self.client.login(username='mesero_test', password='Password123!')

        # Reasignar de Mesa A1 a Mesa B2
        res = self.client.post(reverse('reasignar_mesa'), {
            'asignacion_id': asig.id_asignacion,
            'nueva_mesa_id': self.mesa_b2.id_mesa
        })
        self.assertEqual(res.status_code, 302)

        asig.refresh_from_db()
        self.assertEqual(asig.estado, 'LIBERADA')
        self.assertFalse(self.mesa_a1.esta_ocupada)
        self.assertTrue(self.mesa_b2.esta_ocupada)

    def test_09_entrega_pedido_y_liberacion_mesa(self):
        """Req 15 y 17: Entrega física y liberación automática de la mesa asociada"""
        jornada = Jornada.objects.create(punto_venta=self.pv, usuario_apertura=self.cajero, estado='ABIERTA')
        caja = Caja.objects.create(jornada=jornada, punto_venta=self.pv, usuario=self.cajero)
        venta = Venta.objects.create(caja=caja, total=Decimal('8500'), medio_pago='EFECTIVO', modalidad_atencion='CON_MESA')
        asig = AsignacionMesa.objects.create(mesa=self.mesa_a1, venta=venta, estado='ACTIVA')
        pedido = Pedido.objects.create(venta=venta, estado='PREPARADO', fecha_preparado=timezone.now())

        self.client.login(username='mesero_test', password='Password123!')
        res = self.client.post(reverse('marcar_entregado', args=[pedido.id_pedido]))
        self.assertEqual(res.status_code, 302)

        pedido.refresh_from_db()
        asig.refresh_from_db()
        self.assertEqual(pedido.estado, 'ENTREGADO')
        self.assertEqual(asig.estado, 'LIBERADA')
        self.assertFalse(self.mesa_a1.esta_ocupada)

    def test_10_reportes_estadisticas(self):
        """Req 16 y 18: Consulta de ventas y estadísticas operativas"""
        self.client.login(username='admin_test', password='Password123!')
        res = self.client.get(reverse('reportes_estadisticas'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Ranking: Productos Más Vendidos')
        self.assertContains(res, 'Tiempo Promedio de Entrega')
