from django.db import models

class Mesa(models.Model):
    id_mesa = models.AutoField(primary_key=True)
    punto_venta = models.ForeignKey(
        'catalogo.PuntoVenta',
        on_delete=models.PROTECT,
        related_name='mesas',
        verbose_name="Punto de Venta"
    )
    numero_mesa = models.CharField(max_length=10, verbose_name="Código / Número de Mesa (Ej: A1, B2)")
    capacidad = models.PositiveIntegerField(default=4, verbose_name="Capacidad de personas")
    activa = models.BooleanField(default=True, verbose_name="Habilitada para atención")
    mesa_principal = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='mesas_unidas',
        verbose_name="Unida a mesa principal"
    )

    class Meta:
        db_table = 'mesa'
        verbose_name = 'Mesa'
        verbose_name_plural = 'Mesas'
        ordering = ['numero_mesa']
        unique_together = ('punto_venta', 'numero_mesa')

    def __str__(self):
        return f"Mesa {self.numero_mesa} ({self.punto_venta.nombre})"

    @property
    def es_secundaria(self):
        return self.mesa_principal_id is not None

    @property
    def mesa_raiz(self):
        return self.mesa_principal if self.mesa_principal_id else self

    @property
    def grupo_mesas(self):
        raiz = self.mesa_raiz
        return [raiz] + list(raiz.mesas_unidas.filter(activa=True).order_by('numero_mesa'))

    @property
    def codigo_grupo(self):
        return ' + '.join(m.numero_mesa for m in self.grupo_mesas)

    @property
    def capacidad_total(self):
        return sum(m.capacidad for m in self.grupo_mesas)

    @property
    def tiene_unidas(self):
        return self.mesas_unidas.filter(activa=True).exists()

    @property
    def esta_ocupada(self):
        return self.mesa_raiz.asignaciones.filter(estado='ACTIVA').exists()

    @property
    def asignacion_vigente(self):
        return self.mesa_raiz.asignaciones.filter(estado='ACTIVA').first()


class AsignacionMesa(models.Model):
    ESTADOS = [
        ('ACTIVA', 'Ocupada / Vigente'),
        ('LIBERADA', 'Liberada'),
    ]

    id_asignacion = models.AutoField(primary_key=True)
    mesa = models.ForeignKey(
        Mesa,
        on_delete=models.PROTECT,
        related_name='asignaciones',
        verbose_name="Mesa asignada"
    )
    venta = models.ForeignKey(
        'ventas.Venta',
        on_delete=models.PROTECT,
        related_name='asignaciones_mesa',
        verbose_name="Venta asociada"
    )
    fecha_asignacion = models.DateTimeField(auto_now_add=True, verbose_name="Hora de Asignación")
    fecha_liberacion = models.DateTimeField(null=True, blank=True, verbose_name="Hora de Liberación")
    estado = models.CharField(max_length=20, choices=ESTADOS, default='ACTIVA', verbose_name="Estado de Ocupación")

    class Meta:
        db_table = 'asignacion_mesa'
        verbose_name = 'Asignación de Mesa'
        verbose_name_plural = 'Asignaciones de Mesas'
        ordering = ['-fecha_asignacion']
        indexes = [
            models.Index(fields=['mesa', 'estado'], name='idx_mesa_estado'),
        ]

    def __str__(self):
        return f"{self.mesa.numero_mesa} - Venta #{self.venta_id} ({self.get_estado_display()})"
