from django.db import models

class Comprobante(models.Model):
    TIPOS = [
        ('BOLETA_INTERNA', 'Boleta Interna (No Válida como Boleta Tributaria)'),
        ('PEDIDO_PAGADO', 'Ticket de Retiro en Barra (Productos terminados)'),
        ('COCINA', 'Comanda de Cocina (Solo elaboración propia)'),
    ]

    id_comprobante = models.AutoField(primary_key=True)
    venta = models.ForeignKey(
        'ventas.Venta',
        on_delete=models.PROTECT,
        related_name='comprobantes',
        verbose_name="Venta asociada"
    )
    pedido = models.ForeignKey(
        'cocina.Pedido',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='comprobantes',
        verbose_name="Pedido de cocina (si aplica)"
    )
    tipo_comprobante = models.CharField(max_length=30, choices=TIPOS, verbose_name="Tipo de Comprobante")
    folio = models.CharField(max_length=30, unique=True, verbose_name="Folio Único Correlativo")
    fecha_emision = models.DateTimeField(auto_now_add=True, verbose_name="Fecha y Hora de Emisión")
    cantidad_impresiones = models.PositiveIntegerField(default=1, verbose_name="Cantidad de Impresiones")
    contenido_original = models.JSONField(verbose_name="Instantánea Inmutable JSON")

    class Meta:
        db_table = 'comprobante'
        verbose_name = 'Comprobante'
        verbose_name_plural = 'Comprobantes'
        ordering = ['-fecha_emision']

    def __str__(self):
        return f"{self.get_tipo_comprobante_display()} - Folio {self.folio}"
