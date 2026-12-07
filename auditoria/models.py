from django.db import models
from django.conf import settings

class RegistroAuditoria(models.Model):
    id_registro = models.AutoField(primary_key=True)
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        verbose_name="Usuario responsable"
    )
    tabla_afectada = models.CharField(max_length=50, verbose_name="Tabla o Entidad Afectada")
    id_registro_afectado = models.PositiveIntegerField(verbose_name="ID del Registro Afectado")
    accion = models.CharField(max_length=50, verbose_name="Acción Realizada (CREAR, MODIFICAR, ANULAR, LOGIN, etc.)")
    datos_anteriores = models.JSONField(null=True, blank=True, verbose_name="Datos Anteriores (JSON)")
    datos_nuevos = models.JSONField(null=True, blank=True, verbose_name="Datos Nuevos (JSON)")
    fecha_hora = models.DateTimeField(auto_now_add=True, verbose_name="Fecha y Hora del Evento")

    class Meta:
        db_table = 'registro_auditoria'
        verbose_name = 'Registro de Auditoría'
        verbose_name_plural = 'Registros de Auditoría'
        ordering = ['-fecha_hora']

    def __str__(self):
        usr = self.usuario.username if self.usuario else 'Sistema'
        return f"[{self.fecha_hora:%d/%m/%Y %H:%M}] {usr} - {self.accion} en {self.tabla_afectada} (ID {self.id_registro_afectado})"
