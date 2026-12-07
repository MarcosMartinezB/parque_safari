from django.urls import path
from . import views

urlpatterns = [
    path('cocina/', views.cocina_panel, name='cocina_panel'),
    path('cocina/iniciar/<int:pedido_id>/', views.iniciar_preparacion, name='iniciar_preparacion'),
    path('cocina/preparar/<int:pedido_id>/', views.marcar_preparado, name='marcar_preparado'),
    path('cocina/api/pedidos/', views.api_pedidos_pendientes, name='api_pedidos_pendientes'),
]
