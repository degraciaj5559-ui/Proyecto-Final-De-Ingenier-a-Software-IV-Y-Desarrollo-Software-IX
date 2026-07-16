from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class TipoEvaluacion(models.Model):
    """Catálogo de tipos de evaluación (normalizado a 3FN: antes eran
    choices fijos en el CharField de Evaluacion)."""
    codigo = models.CharField(max_length=20, primary_key=True)
    nombre = models.CharField(max_length=50)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Tipo de evaluación'
        verbose_name_plural = 'Tipos de evaluación'
        ordering = ['orden', 'nombre']

    def __str__(self):
        return self.nombre


class Evaluacion(models.Model):
    curso = models.ForeignKey(
        'cursos.Curso', on_delete=models.CASCADE, related_name='evaluaciones'
    )
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    tipo = models.ForeignKey(
        TipoEvaluacion, on_delete=models.PROTECT,
        related_name='evaluaciones',
        default='tarea',
        verbose_name='Tipo'
    )
    porcentaje = models.DecimalField(
        max_digits=5, decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text='Porcentaje que representa del total del curso'
    )
    fecha_entrega = models.DateField(null=True, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Evaluación'
        verbose_name_plural = 'Evaluaciones'
        ordering = ['curso', 'fecha_entrega']

    def __str__(self):
        return f"{self.curso.codigo} - {self.titulo}"

    def get_tipo_display(self):
        """Compatibilidad: 'tipo' pasó de CharField+choices a FK."""
        return self.tipo.nombre if self.tipo_id else ''


class Calificacion(models.Model):
    evaluacion = models.ForeignKey(
        Evaluacion, on_delete=models.CASCADE, related_name='calificaciones'
    )
    estudiante = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='calificaciones',
        limit_choices_to={'rol': 'estudiante'}
    )
    nota = models.DecimalField(
        max_digits=5, decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    comentario = models.TextField(blank=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Calificación'
        verbose_name_plural = 'Calificaciones'
        unique_together = ['evaluacion', 'estudiante']
        ordering = ['-fecha_registro']

    def __str__(self):
        return f"{self.estudiante.get_full_name()} - {self.evaluacion.titulo}: {self.nota}"

    def get_letra(self):
        if self.nota >= 90:
            return 'A'
        elif self.nota >= 80:
            return 'B'
        elif self.nota >= 70:
            return 'C'
        elif self.nota >= 60:
            return 'D'
        return 'F'

    def aprobado(self):
        return self.nota >= 60
