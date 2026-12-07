from django.urls import path
from . import views

urlpatterns = [
    path('caja/', views.caja_panel, name='caja_panel'),
    path('caja/abrir-jornada/', views.abrir_jornada, name='abrir_jornada'),
    path('caja/cerrar-jornada/', views.cerrar_jornada, name='cerrar_jornada'),
    path('caja/abrir-caja/', views.abrir_caja, name='abrir_caja'),
    path('caja/cerrar-caja/', views.cerrar_caja, name='cerrar_caja'),
    path('caja/movimiento/', views.registrar_movimiento, name='registrar_movimiento'),
]
