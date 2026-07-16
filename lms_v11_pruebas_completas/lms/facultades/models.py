from django.db import models


class Facultad(models.Model):
    codigo = models.CharField(max_length=10, unique=True)
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    mision = models.TextField(blank=True, verbose_name='Misión')
    vision = models.TextField(blank=True, verbose_name='Visión')
    activa = models.BooleanField(default=True)
    imagen_url = models.URLField(blank=True, help_text='URL de imagen representativa')
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Facultad'
        verbose_name_plural = 'Facultades'
        ordering = ['nombre']

    def __str__(self):
        return f"{self.codigo} — {self.nombre}"
