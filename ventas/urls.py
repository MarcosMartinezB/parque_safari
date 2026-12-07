from django.urls import path
from . import views

urlpatterns = [
    path('pos/', views.pos_venta, name='pos_venta'),
    path('pos/api/mesas/', views.api_pos_mesas, name='api_pos_mesas'),
    path('pos/api/catalogo/', views.api_pos_catalogo, name='api_pos_catalogo'),
    path('pos/api/cuentas/', views.api_pos_cuentas, name='api_pos_cuentas'),
    path('pos/confirmar/', views.confirmar_venta, name='confirmar_venta'),
    path('pos/cobrar-cuenta/<int:venta_id>/', views.cobrar_cuenta_mesa, name='cobrar_cuenta_mesa'),
    path('ventas/api/estado/<int:venta_id>/', views.api_estado_venta, name='api_estado_venta'),
    path('ventas/anular/<int:venta_id>/', views.anular_venta, name='anular_venta'),
    path('admin-consumos-internos/', views.consumos_internos_panel, name='consumos_internos_panel'),
    path('admin-consumos-internos/exportar/', views.exportar_consumos_internos_csv, name='exportar_consumos_internos_csv'),
    path('reportes/', views.reportes_estadisticas, name='reportes_estadisticas'),
    path('reportes/exportar/', views.exportar_reportes_csv, name='exportar_reportes_csv'),
]
