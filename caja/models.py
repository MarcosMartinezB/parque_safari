from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from decimal import Decimal

class Jornada(models.Model):
    ESTADOS = [
        ('ABIERTA', 'Jornada Abierta'),
        ('CERRADA', 'Jornada Cerrada'),
    ]

    id_jornada = models.AutoField(primary_key=True)
    punto_venta = models.ForeignKey(
        'catalogo.PuntoVenta',
        on_delete=models.PROTECT,
        related_name='jornadas',
        verbose_name="Punto de Venta"
    )
    usuario_apertura = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='jornadas_abiertas',
        verbose_name="Cajero / Responsable de Apertura"
    )
    usuario_cierre = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='jornadas_cerradas',
        verbose_name="Responsable de Cierre"
    )
    fecha_apertura = models.DateTimeField(auto_now_add=True, verbose_name="Fecha y Hora de Apertura")
    fecha_cierre = models.DateTimeField(null=True, blank=True, verbose_name="Fecha y Hora de Cierre")
    estado = models.CharField(max_length=20, choices=ESTADOS, default='ABIERTA', verbose_name="Estado")

    class Meta:
        db_table = 'jornada'
        verbose_name = 'Jornada Diaria'
        verbose_name_plural = 'Jornadas Diarias'
        ordering = ['-fecha_apertura']

    def __str__(self):
        return f"Jornada #{self.id_jornada} - {self.punto_venta.nombre} ({self.get_estado_display()})"


class Caja(models.Model):
    ESTADOS = [
        ('ABIERTA', 'Caja Abierta'),
        ('CERRADA', 'Caja Cerrada'),
    ]

    id_caja = models.AutoField(primary_key=True)
    jornada = models.ForeignKey(
        Jornada,
        on_delete=models.PROTECT,
        related_name='cajas',
        verbose_name="Jornada asociada (RN-03)"
    )
    punto_venta = models.ForeignKey(
        'catalogo.PuntoVenta',
        on_delete=models.PROTECT,
        related_name='cajas',
        verbose_name="Punto de Venta"
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='cajas',
        verbose_name="Cajero Titular"
    )
    fecha_apertura = models.DateTimeField(auto_now_add=True, verbose_name="Apertura")
    fecha_cierre = models.DateTimeField(null=True, blank=True, verbose_name="Cierre")
    monto_inicial = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name="Fondo Inicial ($)"
    )
    monto_final_esperado = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name="Monto Esperado en Sistema ($)"
    )
    monto_real = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Monto Real Arqueado ($)"
    )
    diferencia = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Diferencia de Cuadratura ($)"
    )
    estado = models.CharField(max_length=20, choices=ESTADOS, default='ABIERTA', verbose_name="Estado")

    class Meta:
        db_table = 'caja'
        verbose_name = 'Caja Individual'
        verbose_name_plural = 'Cajas Individuales'
        ordering = ['-fecha_apertura']

    def __str__(self):
        return f"Caja #{self.id_caja} - {self.usuario.username} ({self.get_estado_display()})"

    def calcular_monto_esperado(self):
        """Calcula monto inicial + ingresos por venta en efectivo + ingresos manuales - egresos manuales"""
        ingresos_manuales = sum(m.monto for m in self.movimientos.filter(tipo_movimiento='INGRESO'))
        egresos_manuales = sum(m.monto for m in self.movimientos.filter(tipo_movimiento='EGRESO'))
        ventas_efectivo = sum(
            v.total for v in self.ventas.filter(medio_pago='EFECTIVO', estado='REGISTRADA')
        )
        return self.monto_inicial + ventas_efectivo + ingresos_manuales - egresos_manuales


class MovimientoCaja(models.Model):
    TIPOS = [
        ('INGRESO', 'Ingreso manual de efectivo'),
        ('EGRESO', 'Retiro / Egreso manual de efectivo'),
        ('VENTA', 'Cobro de venta en efectivo'),
    ]

    id_movimiento = models.AutoField(primary_key=True)
    caja = models.ForeignKey(
        Caja,
        on_delete=models.PROTECT,
        related_name='movimientos',
        verbose_name="Caja"
    )
    tipo_movimiento = models.CharField(max_length=20, choices=TIPOS, verbose_name="Tipo de Movimiento")
    monto = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        verbose_name="Monto ($)"
    )
    motivo = models.CharField(max_length=255, verbose_name="Motivo / Detalle")
    fecha_hora = models.DateTimeField(auto_now_add=True, verbose_name="Fecha y Hora")

    class Meta:
        db_table = 'movimiento_caja'
        verbose_name = 'Movimiento de Caja'
        verbose_name_plural = 'Movimientos de Caja'
        ordering = ['-fecha_hora']

    def __str__(self):
        return f"{self.get_tipo_movimiento_display()} ${self.monto:,.0f} - Caja #{self.caja_id}"
