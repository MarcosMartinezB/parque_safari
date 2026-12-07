from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, Rol

@admin.register(Rol)
class RolAdmin(admin.ModelAdmin):
    list_display = ('id_rol', 'nombre_rol', 'descripcion')
    search_fields = ('nombre_rol',)

@admin.register(Usuario)
class UsuarioCustomAdmin(admin.ModelAdmin):
    list_display = ('id_usuario', 'username', 'nombre_completo', 'rol', 'punto_venta', 'activo', 'is_staff')
    list_filter = ('rol', 'activo', 'punto_venta')
    search_fields = ('username', 'nombre_completo')
