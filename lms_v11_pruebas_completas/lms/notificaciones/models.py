from django.db import models
from django.conf import settings


class TipoNotificacion(models.Model):
    """Catálogo de tipos de notificación (normalizado a 3FN: antes eran
    choices fijos en el CharField de Notificacion)."""
    codigo = models.CharField(max_length=10, primary_key=True)
    nombre = models.CharField(max_length=50)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Tipo de notificación'
        verbose_name_plural = 'Tipos de notificación'
        ordering = ['orden', 'nombre']

    def __str__(self):
        return self.nombre


class Notificacion(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notificaciones'
    )
    titulo = models.CharField(max_length=200)
    mensaje = models.TextField()
    tipo = models.ForeignKey(
        TipoNotificacion, on_delete=models.PROTECT,
        related_name='notificaciones',
        default='info',
        verbose_name='Tipo'
    )
    leida = models.BooleanField(default=False)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Notificación'
        verbose_name_plural = 'Notificaciones'
        ordering = ['-fecha_creacion']

    def __str__(self):
        return f"{self.usuario.username} - {self.titulo}"

    def get_tipo_display(self):
        """Compatibilidad: 'tipo' pasó de CharField+choices a FK."""
        return self.tipo.nombre if self.tipo_id else ''
