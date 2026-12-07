from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal

class PuntoVenta(models.Model):
    id_punto_venta = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre del Punto de Venta")
    ubicacion = models.CharField(max_length=150, blank=True, verbose_name="Ubicación en el Parque")
    activo = models.BooleanField(default=True, verbose_name="Activo")

    class Meta:
        db_table = 'punto_venta'
        verbose_name = 'Punto de Venta'
        verbose_name_plural = 'Puntos de Venta'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    TIPOS_PRODUCTO = [
        ('ELABORACION_PROPIA', 'Elaboración propia (Cocina)'),
        ('TERMINADO', 'Producto terminado (Bebidas, snacks)'),
        ('TICKET_ACTIVIDAD', 'Ticket de actividad / Atracción'),
    ]

    id_producto = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=150, verbose_name="Nombre del Producto")
    descripcion = models.TextField(blank=True, verbose_name="Descripción")
    tipo_producto = models.CharField(
        max_length=30,
        choices=TIPOS_PRODUCTO,
        default='TERMINADO',
        verbose_name="Tipo de Producto"
    )
    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        verbose_name="Precio ($)"
    )
    activo = models.BooleanField(default=True, verbose_name="Activo")

    class Meta:
        db_table = 'producto'
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} (${self.precio:,.0f})"

    @property
    def requiere_preparacion(self):
        """Regla de Negocio RN-05 / RN-10: solo elaboración propia va a cocina"""
        return self.tipo_producto == 'ELABORACION_PROPIA'


class Menu(models.Model):
    id_menu = models.AutoField(primary_key=True)
    punto_venta = models.ForeignKey(
        PuntoVenta,
        on_delete=models.PROTECT,
        related_name='menus',
        verbose_name="Punto de Venta"
    )
    nombre = models.CharField(max_length=100, verbose_name="Nombre del Menú")
    activo = models.BooleanField(default=True, verbose_name="Activo")

    class Meta:
        db_table = 'menu'
        verbose_name = 'Menú'
        verbose_name_plural = 'Menús'

    def __str__(self):
        return f"{self.nombre} - {self.punto_venta.nombre}"


class ItemMenu(models.Model):
    id_item_menu = models.AutoField(primary_key=True)
    menu = models.ForeignKey(
        Menu,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name="Menú"
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name='items_menu',
        verbose_name="Producto"
    )
    orden = models.PositiveIntegerField(default=1, verbose_name="Orden de visualización")
    activo = models.BooleanField(default=True, verbose_name="Habilitado en local")

    class Meta:
        db_table = 'item_menu'
        verbose_name = 'Ítem de Menú'
        verbose_name_plural = 'Ítems de Menú'
        ordering = ['orden', 'producto__nombre']
        unique_together = ('menu', 'producto')

    def __str__(self):
        return f"{self.producto.nombre} en {self.menu.nombre}"
