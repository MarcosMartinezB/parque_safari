"""
Pruebas funcionales de Autenticación, Control de Acceso por Roles (RBAC) y Seguridad.
Cubre Requerimiento 1 (RN-01) y medidas de protección contra fuerza bruta e inyección.
"""
import pytest
from django.urls import reverse
from django.test import Client
from django.conf import settings
from usuarios.models import Usuario


@pytest.mark.django_db
class TestAutenticacionYSeguridad:
    def test_login_exitoso_redirige_segun_rol(self, usuarios_sistema):
        c = Client()
        resp = c.post(reverse('login'), {'username': 'cajero_pytest', 'password': 'Password123!'}, follow=True)
        assert resp.status_code == 200
        assert resp.redirect_chain[-1][0] == reverse('caja_panel')

    def test_login_sin_botones_credenciales_por_defecto(self):
        c = Client()
        resp = c.get(reverse('login'))
        assert resp.status_code == 200
        html = resp.content.decode('utf-8')
        assert 'Safari2026!' not in html
        assert 'admin_safari' not in html

    def test_login_campos_vacios_validado_sin_error_500(self):
        """Valida rechazo controlado ante usuario o contraseña vacíos sin provocar HTTP 500."""
        c = Client()
        for payload in (
            {'username': '', 'password': ''},
            {'username': 'cajero_pytest', 'password': ''},
            {'username': '', 'password': 'Password123!'},
        ):
            resp = c.post(reverse('login'), payload)
            assert resp.status_code == 200
            assert not resp.wsgi_request.user.is_authenticated

    def test_login_usuario_inactivo_bloqueado_rn01(self, roles, punto_venta):
        Usuario.objects.create_user(
            username='inactivo_rn01',
            password='Password123!',
            nombre_completo='Cuenta Desactivada',
            rol=roles['cajero'],
            punto_venta=punto_venta,
            activo=False,
        )
        c = Client()
        resp = c.post(reverse('login'), {'username': 'inactivo_rn01', 'password': 'Password123!'})
        assert resp.status_code == 200
        assert not resp.wsgi_request.user.is_authenticated

    def test_bloqueo_fuerza_bruta_tras_5_intentos(self, usuarios_sistema):
        c = Client()
        for _ in range(5):
            c.post(reverse('login'), {'username': 'cajero_pytest', 'password': 'WrongPassword!'})
        # El 6to intento incluso con contraseña correcta debe ser bloqueado
        resp = c.post(reverse('login'), {'username': 'cajero_pytest', 'password': 'Password123!'})
        assert resp.status_code == 200
        assert not resp.wsgi_request.user.is_authenticated
        assert 'bloqueado' in resp.content.decode('utf-8').lower()

    def test_logout_post_invalida_sesion(self, cajero_client):
        resp = cajero_client.post(reverse('logout'))
        assert resp.status_code == 302
        assert resp.url == reverse('login')

    def test_usuario_sin_rol_muestra_pantalla_informativa(self, usuarios_sistema):
        c = Client()
        c.force_login(usuarios_sistema['sin_rol'])
        resp = c.get(reverse('panel_redireccion'))
        assert resp.status_code == 200
        assert 'Cuenta sin perfil asignado' in resp.content.decode('utf-8')

    def test_rbac_bloquea_rutas_no_autorizadas(self, cajero_client, mesero_client, cocinero_client):
        # Cajero no puede acceder a mantenedores ni reportes de administrador
        assert cajero_client.get(reverse('admin_panel')).status_code == 403
        assert cajero_client.get(reverse('gestion_usuarios')).status_code == 403
        assert cajero_client.get(reverse('gestion_productos')).status_code == 403
        assert cajero_client.get(reverse('reportes_estadisticas')).status_code == 403
        assert cajero_client.get(reverse('panel_auditoria')).status_code == 403

        # Mesero no puede acceder a caja ni POS ni cocina
        assert mesero_client.get(reverse('caja_panel')).status_code == 403
        assert mesero_client.get(reverse('pos_venta')).status_code == 403
        assert mesero_client.get(reverse('cocina_panel')).status_code == 403

        # Cocinero no puede acceder a POS ni salón
        assert cocinero_client.get(reverse('pos_venta')).status_code == 403
        assert cocinero_client.get(reverse('mesero_panel')).status_code == 403

    def test_acceso_anonimo_redirige_a_login(self):
        c = Client()
        rutas = [
            'admin_panel', 'gestion_usuarios', 'caja_panel', 'pos_venta',
            'cocina_panel', 'mesero_panel', 'gestion_mesas', 'gestion_productos',
            'gestion_menus', 'gestion_puntos_venta', 'consumos_internos_panel',
            'reportes_estadisticas', 'panel_auditoria',
        ]
        for nombre in rutas:
            resp = c.get(reverse(nombre))
            assert resp.status_code == 302, f"Ruta {nombre} debería redirigir a login"
            assert '/login/' in resp.url

    def test_proteccion_csrf_y_sql_injection_en_login(self, usuarios_sistema):
        assert 'django.middleware.csrf.CsrfViewMiddleware' in settings.MIDDLEWARE
        c = Client()
        resp = c.post(reverse('login'), {'username': "' OR '1'='1", 'password': "' OR '1'='1"})
        assert resp.status_code == 200
        assert not resp.wsgi_request.user.is_authenticated

    def test_xss_escapado_en_login(self):
        c = Client()
        resp = c.post(reverse('login'), {'username': '<script>alert(1)</script>', 'password': 'Password123!'})
        assert resp.status_code == 200
        assert '<script>alert(1)</script>' not in resp.content.decode('utf-8')

    def test_xss_almacenado_y_sqli_en_mantenedores_y_reportes(
        self, admin_client, cajero_client, caja_abierta, productos_catalogo
    ):
        import json
        # XSS en creación de producto
        payload_xss = '<script>alert("xss")</script>'
        admin_client.post(reverse('gestion_productos'), {
            'action': 'crear',
            'nombre': payload_xss,
            'tipo_producto': 'TERMINADO',
            'precio': '2500',
            'descripcion': '<img src=x onerror=alert(1)>',
        })
        html_prod = admin_client.get(reverse('gestion_productos')).content.decode('utf-8')
        assert payload_xss not in html_prod
        assert '&lt;script&gt;alert' in html_prod

        # XSS en motivo de movimiento de caja
        cajero_client.post(reverse('registrar_movimiento'), {
            'caja_id': caja_abierta.id_caja,
            'tipo_movimiento': 'INGRESO',
            'monto': '5000',
            'motivo': '<script>document.cookie</script>',
        })
        html_caja = cajero_client.get(reverse('caja_panel')).content.decode('utf-8')
        assert '<script>document.cookie</script>' not in html_caja
        assert '&lt;script&gt;document.cookie&lt;/script&gt;' in html_caja

        # XSS en observación culinaria de comanda en KDS
        cajero_client.post(
            reverse('confirmar_venta'),
            data=json.dumps({
                'caja_id': caja_abierta.id_caja,
                'medio_pago': 'EFECTIVO',
                'modalidad_atencion': 'VENTA_RAPIDA',
                'items': [{
                    'producto_id': productos_catalogo['lomito'].id_producto,
                    'cantidad': 1,
                    'observacion': '<script>alert(9)</script>',
                }],
            }),
            content_type='application/json',
        )
        html_kds = admin_client.get(reverse('cocina_panel')).content.decode('utf-8')
        assert '<script>alert(9)</script>' not in html_kds
        assert '&lt;script&gt;alert(9)&lt;/script&gt;' in html_kds

        # SQLi en filtro de fechas de reportes no rompe ni inyecta SQL
        resp_sqli = admin_client.get(
            reverse('reportes_estadisticas') + "?fecha_inicio=2026-01-01' OR '1'='1&fecha_fin=2026-12-31; DROP TABLE venta;--"
        )
        assert resp_sqli.status_code == 200

    def test_anti_idor_caja_ajena_y_cabeceras_seguridad(self, roles, punto_venta, jornada_abierta, caja_abierta, productos_catalogo):
        import json
        otro_cajero = Usuario.objects.create_user(
            username='otro_cajero_idor',
            password='Password123!',
            nombre_completo='Otro Cajero',
            rol=roles['cajero'],
            punto_venta=punto_venta,
            activo=True,
        )
        c_otro = Client()
        c_otro.force_login(otro_cajero)

        # Intentar registrar venta usando la caja abierta de otro cajero -> HTTP 400
        resp_idor = c_otro.post(
            reverse('confirmar_venta'),
            data=json.dumps({
                'caja_id': caja_abierta.id_caja,
                'medio_pago': 'EFECTIVO',
                'modalidad_atencion': 'VENTA_RAPIDA',
                'items': [{'producto_id': productos_catalogo['bebida'].id_producto, 'cantidad': 1}],
            }),
            content_type='application/json',
        )
        assert resp_idor.status_code == 400

        # Verificar cabeceras de seguridad en respuesta HTTP
        resp_hdr = c_otro.get(reverse('caja_panel'))
        assert resp_hdr.headers.get('X-Frame-Options') == 'DENY'
        assert resp_hdr.headers.get('X-Content-Type-Options') == 'nosniff'

    def test_rbac_comprobantes_menor_privilegio_h11(
        self, cajero_client, mesero_client, cocinero_client, admin_client, caja_abierta, productos_catalogo
    ):
        import json
        from comprobantes.models import Comprobante

        resp = cajero_client.post(
            reverse('confirmar_venta'),
            data=json.dumps({
                'caja_id': caja_abierta.id_caja,
                'medio_pago': 'EFECTIVO',
                'modalidad_atencion': 'VENTA_RAPIDA',
                'items': [
                    {'producto_id': productos_catalogo['lomito'].id_producto, 'cantidad': 1},
                    {'producto_id': productos_catalogo['bebida'].id_producto, 'cantidad': 1},
                ],
            }),
            content_type='application/json',
        )
        assert resp.status_code == 200
        venta_id = resp.json()['venta_id']
        comps = {c.tipo_comprobante: c for c in Comprobante.objects.filter(venta_id=venta_id)}

        # Cajero y Admin acceden a los 3 documentos
        for cli in (cajero_client, admin_client):
            for tipo in ('BOLETA_INTERNA', 'PEDIDO_PAGADO', 'COCINA'):
                assert cli.get(reverse('ver_comprobante', args=[comps[tipo].id_comprobante])).status_code == 200

        # Cocinero solo accede a COCINA; BOLETA_INTERNA y PEDIDO_PAGADO devuelven HTTP 403
        assert cocinero_client.get(reverse('ver_comprobante', args=[comps['COCINA'].id_comprobante])).status_code == 200
        assert cocinero_client.get(reverse('ver_comprobante', args=[comps['BOLETA_INTERNA'].id_comprobante])).status_code == 403
        assert cocinero_client.get(reverse('ver_comprobante', args=[comps['PEDIDO_PAGADO'].id_comprobante])).status_code == 403

        # Mesero accede a COCINA y PEDIDO_PAGADO, pero no a BOLETA_INTERNA (HTTP 403)
        assert mesero_client.get(reverse('ver_comprobante', args=[comps['COCINA'].id_comprobante])).status_code == 200
        assert mesero_client.get(reverse('ver_comprobante', args=[comps['PEDIDO_PAGADO'].id_comprobante])).status_code == 200
        assert mesero_client.get(reverse('ver_comprobante', args=[comps['BOLETA_INTERNA'].id_comprobante])).status_code == 403
