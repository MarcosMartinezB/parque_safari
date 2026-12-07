from django.contrib import admin
from .models import Jornada, Caja, MovimientoCaja

@admin.register(Jornada)
class JornadaAdmin(admin.ModelAdmin):
    list_display = ('id_jornada', 'punto_venta', 'usuario_apertura', 'fecha_apertura', 'estado')
    list_filter = ('estado', 'punto_venta')

@admin.register(Caja)
class CajaAdmin(admin.ModelAdmin):
    list_display = ('id_caja', 'jornada', 'punto_venta', 'usuario', 'monto_inicial', 'estado')
    list_filter = ('estado', 'punto_venta')

@admin.register(MovimientoCaja)
class MovimientoCajaAdmin(admin.ModelAdmin):
    list_display = ('id_movimiento', 'caja', 'tipo_movimiento', 'monto', 'motivo', 'fecha_hora')
