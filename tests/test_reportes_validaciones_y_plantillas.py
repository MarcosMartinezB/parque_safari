"""
Pruebas funcionales de Reportes, Auditoría, Validaciones de Usuarios/Fechas
y Renderizado Completo de todas las Plantillas del Sistema (incluyendo errores).
Cubre Requerimientos 16, 18 y verificación integral del Frontend.
"""
import json
import pytest
from django.urls import reverse
from django.template.loader import render_to_string
from usuarios.models import Usuario


@pytest.mark.django_db
class TestReportesValidacionesYPlantillas:
    def test_reportes_estadisticas_y_validacion_rango_fechas(
        self, admin_client, cajero_client, caja_abierta, productos_catalogo
    ):
        # Generar una venta para que aparezca en el ranking
        cajero_client.post(
            reverse('confirmar_venta'),
            data=json.dumps({
                'caja_id': caja_abierta.id_caja,
                'medio_pago': 'EFECTIVO',
                'modalidad_atencion': 'VENTA_RAPIDA',
                'items': [{'producto_id': productos_catalogo['ticket'].id_producto, 'cantidad': 3}],
            }),
            content_type='application/json',
        )

        # Reporte normal
        resp = admin_client.get(reverse('reportes_estadisticas'))
        assert resp.status_code == 200
        assert 'Ticket Safari Grandes Felinos' in resp.content.decode('utf-8')

        # Fechas invertidas no deben romper la vista (se corrigen con advertencia)
        resp_inv = admin_client.get(reverse('reportes_estadisticas') + '?fecha_inicio=2026-12-31&fecha_fin=2026-01-01')
        assert resp_inv.status_code == 200

        # Fechas corruptas no deben arrojar HTTP 500
        resp_bad = admin_client.get(reverse('reportes_estadisticas') + '?fecha_inicio=no-fecha&fecha_fin=otra')
        assert resp_bad.status_code == 200

    def test_validacion_creacion_usuario_en_servidor(self, admin_client, roles):
        # Username con espacios / caracteres inválidos -> rechazado
        admin_client.post(reverse('gestion_usuarios'), {
            'action': 'crear',
            'username': 'user con espacios!',
            'nombre_completo': 'Usuario Prueba',
            'password': 'Password123!',
            'password_confirm': 'Password123!',
            'rol': roles['cajero'].id_rol,
        })
        assert not Usuario.objects.filter(username='user con espacios!').exists()

        # Contraseñas distintas -> rechazado
        admin_client.post(reverse('gestion_usuarios'), {
            'action': 'crear',
            'username': 'nuevo_cajero',
            'nombre_completo': 'Nuevo Cajero',
            'password': 'Password123!',
            'password_confirm': 'Diferente123!',
            'rol': roles['cajero'].id_rol,
        })
        assert not Usuario.objects.filter(username='nuevo_cajero').exists()

        # Creación válida -> aceptada
        admin_client.post(reverse('gestion_usuarios'), {
            'action': 'crear',
            'username': 'nuevo_cajero',
            'nombre_completo': 'Nuevo Cajero Safari',
            'password': 'Password123!',
            'password_confirm': 'Password123!',
            'rol': roles['cajero'].id_rol,
        })
        assert Usuario.objects.filter(username='nuevo_cajero', activo=True).exists()

    def test_todas_las_vistas_principales_renderizan_ok_con_identidad_safari(
        self, admin_client, punto_venta, productos_catalogo, mesas_restaurante
    ):
        vistas_admin = [
            'admin_panel',
            'gestion_usuarios',
            'caja_panel',
            'cocina_panel',
            'mesero_panel',
            'gestion_mesas',
            'gestion_productos',
            'gestion_menus',
            'gestion_puntos_venta',
            'consumos_internos_panel',
            'reportes_estadisticas',
            'panel_auditoria',
        ]
        for vista in vistas_admin:
            resp = admin_client.get(reverse(vista))
            assert resp.status_code == 200, f"La vista {vista} devolvió {resp.status_code}"
            html = resp.content.decode('utf-8')
            assert 'logo_parque_safari.png' in html
            assert 'validaciones.js' in html

    def test_plantillas_de_error_corporativas_renderizan_sin_fallos(self):
        for tpl in ('400.html', '403.html', '404.html', '500.html'):
            rendered = render_to_string(tpl)
            assert 'Parque Safari' in rendered
            assert 'logo_parque_safari.png' in rendered

    def test_limites_caracteres_y_plantillas_sin_jerga_academica(
        self, admin_client, punto_venta, productos_catalogo, mesas_restaurante
    ):
        import re
        from catalogo.models import Producto

        # Nombre de producto > 60 caracteres debe rechazarse en servidor
        nombre_largo = 'X' * 61
        admin_client.post(reverse('gestion_productos'), {
            'action': 'crear',
            'nombre': nombre_largo,
            'tipo_producto': 'TERMINADO',
            'precio': '2500',
        })
        assert not Producto.objects.filter(nombre=nombre_largo).exists()

        # Todas las vistas renderizadas deben estar libres de nomenclatura académica/técnica interna
        patron_prohibido = re.compile(r'RN-\d+|HU-\d+|REQ-\d+|\bRBAC\b|\bRequerimiento\b|\bReq\.|baja l.gica|\bKDS\b|\bFIFO\b|\bJSON\b', re.IGNORECASE)
        for vista in (
            'admin_panel', 'gestion_usuarios', 'caja_panel', 'cocina_panel',
            'mesero_panel', 'gestion_mesas', 'gestion_productos', 'gestion_menus',
            'gestion_puntos_venta', 'consumos_internos_panel', 'reportes_estadisticas',
            'panel_auditoria',
        ):
            html = admin_client.get(reverse(vista)).content.decode('utf-8')
            html_visible = re.sub(r'<script\b[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
            match = patron_prohibido.search(html_visible)
            assert match is None, f"La vista {vista} contiene texto técnico no deseado: {match.group(0)}"

    def test_debug_desactivado_muestra_404_corporativo_y_sirve_estaticos(self, client):
        from django.conf import settings
        assert settings.DEBUG is False

        resp_404 = client.get('/aa')
        assert resp_404.status_code == 404
        html = resp_404.content.decode('utf-8')
        assert 'Página No Encontrada (404)' in html
        assert 'Request URL:' not in html

        resp_css = client.get('/static/css/styles.css')
        assert resp_css.status_code == 200
