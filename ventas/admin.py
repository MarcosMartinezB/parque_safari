from django.contrib import admin
from .models import Venta, DetalleVenta, Descuento

class DetalleVentaInline(admin.TabularInline):
    model = DetalleVenta
    extra = 0

@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    list_display = ('id_venta', 'caja', 'fecha_hora', 'total', 'medio_pago', 'modalidad_atencion', 'estado')
    list_filter = ('medio_pago', 'modalidad_atencion', 'estado')
    inlines = [DetalleVentaInline]

@admin.register(Descuento)
class DescuentoAdmin(admin.ModelAdmin):
    list_display = ('id_descuento', 'nombre', 'porcentaje', 'activo')
