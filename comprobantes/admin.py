from django.contrib import admin
from .models import Comprobante

@admin.register(Comprobante)
class ComprobanteAdmin(admin.ModelAdmin):
    list_display = ('id_comprobante', 'folio', 'tipo_comprobante', 'venta', 'fecha_emision', 'cantidad_impresiones')
    list_filter = ('tipo_comprobante',)
    search_fields = ('folio',)
