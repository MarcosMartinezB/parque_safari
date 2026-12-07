from django.db import models

class Pedido(models.Model):
    ESTADOS = [
        ('PENDIENTE', 'Pendiente en Cocina'),
        ('EN_PREPARACION', 'En Preparación'),
        ('PREPARADO', 'Preparado / Listo para Entrega'),
        ('ENTREGADO', 'Entregado al Visitante'),
        ('CANCELADO', 'Cancelado'),
    ]

    id_pedido = models.AutoField(primary_key=True)
    venta = models.ForeignKey(
        'ventas.Venta',
        on_delete=models.PROTECT,
        related_name='pedidos',
        verbose_name="Venta asociada"
    )
    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='PENDIENTE',
        verbose_name="Estado de Preparación"
    )
    es_adicion = models.BooleanField(default=False, verbose_name="Es Comanda Adicional / Extras")
    motivo_cancelacion = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        verbose_name="Motivo de Cancelación"
    )
    fecha_registro = models.DateTimeField(auto_now_add=True, verbose_name="Fecha y Hora de Ingreso")
    fecha_preparado = models.DateTimeField(null=True, blank=True, verbose_name="Fecha y Hora de Preparación")
    fecha_entrega = models.DateTimeField(null=True, blank=True, verbose_name="Fecha y Hora de Entrega")

    class Meta:
        db_table = 'pedido'
        verbose_name = 'Pedido de Cocina'
        verbose_name_plural = 'Pedidos de Cocina'
        ordering = ['fecha_registro']
        indexes = [
            models.Index(fields=['estado', 'fecha_registro'], name='idx_pedido_estado_fecha'),
        ]

    def __str__(self):
        return f"Comanda #{self.id_pedido} - Venta #{self.venta_id} ({self.get_estado_display()})"

    @property
    def items_cocina(self):
        """Retorna exclusivamente los ítems de elaboración propia vigentes de esta comanda."""
        if self.detalles_cocina.exists():
            return self.detalles_cocina.filter(anulado=False, producto__tipo_producto='ELABORACION_PROPIA')
        return self.venta.detalles.filter(anulado=False, producto__tipo_producto='ELABORACION_PROPIA')

    @property
    def asignacion_activa(self):
        """Retorna la asignación de mesa vigente (ACTIVA) asociada a la venta, si existe."""
        return self.venta.asignaciones_mesa.filter(estado='ACTIVA').first()
