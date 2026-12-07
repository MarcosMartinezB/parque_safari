from django.urls import path
from . import views

urlpatterns = [
    path('salon/', views.mesero_panel, name='mesero_panel'),
    path('salon/api/estado/', views.api_salon_estado, name='api_salon_estado'),
    path('salon/tomar-pedido/', views.tomar_pedido_mesa, name='tomar_pedido_mesa'),
    path('salon/solicitar-cuenta/<int:venta_id>/', views.solicitar_cuenta_mesa, name='solicitar_cuenta_mesa'),
    path('salon/cancelar-pedido/<int:pedido_id>/', views.cancelar_pedido_cocina, name='cancelar_pedido_cocina'),
    path('salon/registrar-fuga/<int:venta_id>/', views.registrar_fuga_mesa, name='registrar_fuga_mesa'),
    path('salon/entregar/<int:pedido_id>/', views.marcar_entregado, name='marcar_entregado'),
    path('salon/reasignar/', views.reasignar_mesa, name='reasignar_mesa'),
    path('salon/unificar/', views.unificar_mesas, name='unificar_mesas'),
    path('salon/separar/<int:mesa_id>/', views.separar_mesas, name='separar_mesas'),
    path('salon/liberar/<int:mesa_id>/', views.liberar_mesa_manual, name='liberar_mesa_manual'),
    path('admin-mesas/', views.gestion_mesas, name='gestion_mesas'),
]
