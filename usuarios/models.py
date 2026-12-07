from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin

class Rol(models.Model):
    ROLES_SISTEMA = [
        ('Administrador', 'Administrador'),
        ('Cajero', 'Cajero'),
        ('Mesero', 'Mesero'),
        ('Cocinero', 'Cocinero'),
    ]

    id_rol = models.AutoField(primary_key=True)
    nombre_rol = models.CharField(max_length=50, unique=True, choices=ROLES_SISTEMA, verbose_name="Nombre del Rol")
    descripcion = models.CharField(max_length=255, verbose_name="Descripción de responsabilidades")

    class Meta:
        db_table = 'rol'
        verbose_name = 'Rol'
        verbose_name_plural = 'Roles'
        ordering = ['nombre_rol']

    def __str__(self):
        return self.nombre_rol


class UsuarioManager(BaseUserManager):
    def create_user(self, username, password=None, **extra_fields):
        if not username:
            raise ValueError('El usuario debe tener un username.')
        username = self.normalize_email(username) if '@' in username else username.strip()
        user = self.model(username=username, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('activo', True)

        # Asignar o crear rol Administrador
        rol_admin, _ = Rol.objects.get_or_create(
            nombre_rol='Administrador',
            defaults={'descripcion': 'Acceso total y configuración del sistema'}
        )
        extra_fields.setdefault('rol', rol_admin)
        extra_fields.setdefault('nombre_completo', 'Administrador Principal')

        return self.create_user(username, password, **extra_fields)


class Usuario(AbstractBaseUser, PermissionsMixin):
    id_usuario = models.AutoField(primary_key=True)
    rol = models.ForeignKey(
        Rol,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='usuarios',
        verbose_name="Rol asignado"
    )
    punto_venta = models.ForeignKey(
        'catalogo.PuntoVenta',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='usuarios',
        verbose_name="Punto de Venta asignado"
    )
    username = models.CharField(max_length=60, unique=True, verbose_name="Nombre de usuario")
    nombre_completo = models.CharField(max_length=150, verbose_name="Nombre completo")
    activo = models.BooleanField(default=True, verbose_name="Cuenta activa (RN-01)")
    habilitado_consumo_interno = models.BooleanField(default=False, verbose_name="Habilitado para consumo interno")
    is_staff = models.BooleanField(default=False, verbose_name="Acceso al Django Admin")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de registro")

    objects = UsuarioManager()

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []

    class Meta:
        db_table = 'usuario'
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
        ordering = ['nombre_completo']

    def __str__(self):
        rol_str = self.rol.nombre_rol if self.rol else 'Sin Rol'
        return f"{self.nombre_completo} ({self.username}) - {rol_str}"

    @property
    def is_active(self):
        return self.activo

    @is_active.setter
    def is_active(self, val):
        self.activo = val

    def tiene_rol(self, *roles):
        """Verifica si el usuario posee alguno de los roles indicados o es superusuario."""
        if self.is_superuser:
            return True
        if self.rol and self.rol.nombre_rol in roles:
            return True
        return False
