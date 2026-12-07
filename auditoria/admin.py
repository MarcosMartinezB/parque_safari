from django.contrib import admin
from .models import RegistroAuditoria

@admin.register(RegistroAuditoria)
class RegistroAuditoriaAdmin(admin.ModelAdmin):
    list_display = ('id_registro', 'fecha_hora', 'usuario', 'accion', 'tabla_afectada', 'id_registro_afectado')
    list_filter = ('accion', 'tabla_afectada')
    search_fields = ('accion', 'tabla_afectada')
