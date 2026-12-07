from django.urls import path
from . import views

urlpatterns = [
    path('catalogo/productos/', views.gestion_productos, name='gestion_productos'),
    path('catalogo/locales/', views.gestion_puntos_venta, name='gestion_puntos_venta'),
    path('catalogo/menus/', views.gestion_menus, name='gestion_menus'),
]
