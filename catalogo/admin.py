from django.contrib import admin
from .models import PuntoVenta, Producto, Menu, ItemMenu

@admin.register(PuntoVenta)
class PuntoVentaAdmin(admin.ModelAdmin):
    list_display = ('id_punto_venta', 'nombre', 'ubicacion', 'activo')
    list_filter = ('activo',)

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('id_producto', 'nombre', 'tipo_producto', 'precio', 'activo')
    list_filter = ('tipo_producto', 'activo')
    search_fields = ('nombre',)

@admin.register(Menu)
class MenuAdmin(admin.ModelAdmin):
    list_display = ('id_menu', 'nombre', 'punto_venta', 'activo')

@admin.register(ItemMenu)
class ItemMenuAdmin(admin.ModelAdmin):
    list_display = ('id_item_menu', 'menu', 'producto', 'orden', 'activo')
