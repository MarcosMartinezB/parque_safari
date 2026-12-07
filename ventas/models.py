from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from decimal import Decimal

class Descuento(models.Model):
    id_descuento = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100, verbose_name="Nombre del Convenio / Promoción")
    porcentaje = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Porcentaje Descuento (%)"
    )
    activo = models.BooleanField(default=True, verbose_name="Activo")

    class Meta:
        db_table = 'descuento'
        verbose_name = 'Descuento / Convenio'
        verbose_name_plural = 'Descuentos / Convenios'

    def __str__(self):
        return f"{self.nombre} ({self.porcentaje}%)"


class Venta(models.Model):
    MEDIOS_PAGO = [
        ('PENDIENTE', 'Por Definir (Cuenta Abierta)'),
        ('EFECTIVO', 'Efectivo'),
        ('DEBITO', 'Tarjeta de Débito'),
        ('CREDITO', 'Tarjeta de Crédito'),
        ('TRANSFERENCIA', 'Transferencia Bancaria'),
        ('CONSUMO_INTERNO', 'Consumo Interno Autorizado'),
    ]

    MODALIDADES = [
        ('VENTA_RAPIDA', 'Venta Rápida (Retiro en Barra)'),
        ('CON_MESA', 'Atención en Mesa'),
    ]

    ESTADOS = [
        ('ABIERTA', 'Cuenta Abierta en Mesa'),
        ('CUENTA_SOLICITADA', 'Cuenta Solicitada / Por Cobrar'),
        ('REGISTRADA', 'Registrada / Pagada'),
        ('ANULADA', 'Anulada'),
        ('FUGA', 'Retiro sin Pago (Fuga)'),
    ]

    id_venta = models.AutoField(primary_key=True)
    caja = models.ForeignKey(
        'caja.Caja',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='ventas',
        verbose_name="Caja Emisora"
    )
    punto_venta = models.ForeignKey(
        'catalogo.PuntoVenta',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='ventas',
        verbose_name="Punto de Venta"
    )
    mesero = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='ventas_atendidas',
        verbose_name="Mesero que Atendió"
    )
    usuario_consumidor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='consumos_internos',
        verbose_name="Trabajador (Solo Consumo Interno)"
    )
    fecha_hora = models.DateTimeField(auto_now_add=True, verbose_name="Fecha y Hora de Venta")
    total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Total Cobrado ($)"
    )
    medio_pago = models.CharField(max_length=25, choices=MEDIOS_PAGO, verbose_name="Medio de Pago")
    modalidad_atencion = models.CharField(
        max_length=20,
        choices=MODALIDADES,
        default='VENTA_RAPIDA',
        verbose_name="Modalidad de Atención"
    )
    estado = models.CharField(max_length=20, choices=ESTADOS, default='REGISTRADA', verbose_name="Estado de Venta")
    motivo_incidencia = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        verbose_name="Motivo de Anulación / Fuga"
    )

    class Meta:
        db_table = 'venta'
        verbose_name = 'Venta'
        verbose_name_plural = 'Ventas'
        ordering = ['-fecha_hora']
        indexes = [
            models.Index(fields=['caja', 'fecha_hora'], name='idx_venta_caja_fecha'),
        ]

    def __str__(self):
        return f"Venta #{self.id_venta} - ${self.total:,.0f} ({self.get_medio_pago_display()})"

    @property
    def nombre_punto_venta(self):
        if self.punto_venta_id:
            return self.punto_venta.nombre
        if self.caja_id and self.caja.punto_venta_id:
            return self.caja.punto_venta.nombre
        return 'Parque Safari'

    @property
    def contiene_elaboracion_propia(self):
        """Verifica si hay productos vigentes que requieran preparación en cocina."""
        return self.detalles.filter(anulado=False, producto__tipo_producto='ELABORACION_PROPIA').exists()


class DetalleVenta(models.Model):
    id_detalle_venta = models.AutoField(primary_key=True)
    venta = models.ForeignKey(
        Venta,
        on_delete=models.PROTECT,
        related_name='detalles',
        verbose_name="Venta"
    )
    producto = models.ForeignKey(
        'catalogo.Producto',
        on_delete=models.PROTECT,
        related_name='detalles_venta',
        verbose_name="Producto"
    )
    descuento = models.ForeignKey(
        Descuento,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        verbose_name="Descuento aplicado"
    )
    cantidad = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        verbose_name="Cantidad"
    )
    precio_original = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        verbose_name="Precio Lista ($)"
    )
    precio_aplicado = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Precio Cobrado ($)"
    )
    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Subtotal ($)"
    )
    observacion = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Observación Culinaria / Personalización"
    )
    pedido = models.ForeignKey(
        'cocina.Pedido',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='detalles_cocina',
        verbose_name="Comanda asociada"
    )
    anulado = models.BooleanField(default=False, verbose_name="Ítem Cancelado")

    class Meta:
        db_table = 'detalle_venta'
        verbose_name = 'Detalle de Venta'
        verbose_name_plural = 'Detalles de Venta'

    def __str__(self):
        return f"{self.cantidad}x {self.producto.nombre} = ${self.subtotal:,.0f}"

    def save(self, *args, **kwargs):
        self.subtotal = self.cantidad * self.precio_aplicado
        super().save(*args, **kwargs)
