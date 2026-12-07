from django.urls import path
from . import views

urlpatterns = [
    path('comprobante/<int:comprobante_id>/', views.ver_comprobante, name='ver_comprobante'),
]
