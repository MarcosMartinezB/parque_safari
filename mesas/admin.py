from django.contrib import admin
from .models import Mesa, AsignacionMesa

@admin.register(Mesa)
class MesaAdmin(admin.ModelAdmin):
    list_display = ('id_mesa', 'punto_venta', 'numero_mesa', 'capacidad', 'activa')
    list_filter = ('punto_venta', 'activa')

@admin.register(AsignacionMesa)
class AsignacionMesaAdmin(admin.ModelAdmin):
    list_display = ('id_asignacion', 'mesa', 'venta', 'fecha_asignacion', 'estado')
    list_filter = ('estado',)
