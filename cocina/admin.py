from django.contrib import admin
from .models import Pedido

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ('id_pedido', 'venta', 'estado', 'fecha_registro', 'fecha_preparado', 'fecha_entrega')
    list_filter = ('estado',)
