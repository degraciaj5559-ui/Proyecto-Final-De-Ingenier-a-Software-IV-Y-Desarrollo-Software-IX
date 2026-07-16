from decimal import Decimal

from django.conf import settings
from django.db import models


class CitaMatricula(models.Model):
    """Cita de matrícula individual por estudiante y período (comportamiento
    real de la UTP): cada estudiante recibe una fecha/hora propia dentro de
    la ventana general de matrícula del período, en vez de que todos entren
    al mismo tiempo. No requiere reestructurar tablas existentes: solo se
    relaciona con Usuario y PeriodoAcademico (3FN)."""

    estudiante = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE, related_name='citas_matricula',
        limit_choices_to={'rol': 'estudiante'}
    )
    periodo = models.ForeignKey(
        'cursos.PeriodoAcademico', on_delete=models.CASCADE, related_name='citas_matricula'
    )
    fecha_hora_inicio = models.DateTimeField(
        verbose_name='Inicio de la cita',
        help_text='Momento a partir del cual este estudiante puede armar/confirmar su horario.'
    )
    fecha_hora_fin = models.DateTimeField(
        verbose_name='Fin de la cita',
        help_text='Momento hasta el cual es válida la cita (después sigue abierta la '
                   'matrícula general, pero ya sin la prioridad de la cita).'
    )
    prioridad = models.PositiveIntegerField(
        default=0,
        help_text='Orden de asignación de citas: menor número = cita más temprana. '
                   'Se calcula típicamente por créditos aprobados / año de la carrera.'
    )
    generada_automaticamente = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Cita de matrícula'
        verbose_name_plural = 'Citas de matrícula'
        unique_together = ['estudiante', 'periodo']
        ordering = ['fecha_hora_inicio']

    def __str__(self):
        return f"Cita de {self.estudiante.get_full_name()} — {self.periodo.nombre}"

    def vigente_en(self, momento):
        return self.fecha_hora_inicio <= momento


class TipoBeca(models.Model):
    """Catálogo de tipos de beca (3FN)."""
    codigo = models.CharField(max_length=20, primary_key=True)
    nombre = models.CharField(max_length=100)
    porcentaje_default = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal('0'),
        help_text='Porcentaje de cobertura sugerido para este tipo de beca.'
    )
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Tipo de beca'
        verbose_name_plural = 'Tipos de beca'
        ordering = ['orden', 'nombre']

    def __str__(self):
        return self.nombre


class Beca(models.Model):
    """Beca vinculada al expediente del estudiante para un período dado."""
    estudiante = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE, related_name='becas',
        limit_choices_to={'rol': 'estudiante'}
    )
    periodo = models.ForeignKey(
        'cursos.PeriodoAcademico', on_delete=models.CASCADE, related_name='becas'
    )
    tipo = models.ForeignKey(TipoBeca, on_delete=models.PROTECT, related_name='becas')
    porcentaje_cobertura = models.DecimalField(
        max_digits=5, decimal_places=2,
        help_text='Porcentaje del monto de matrícula que cubre esta beca (0-100).'
    )
    aprobada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True, blank=True,
        related_name='becas_aprobadas',
        limit_choices_to={'rol__in': ['administrador']},
        verbose_name='Aprobada por'
    )
    fecha_otorgamiento = models.DateField()
    documento_respaldo = models.FileField(
        upload_to='becas/', null=True, blank=True,
        help_text='Documento que respalda la beca (resolución, constancia, etc.)'
    )
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Beca'
        verbose_name_plural = 'Becas'
        unique_together = ['estudiante', 'periodo']
        ordering = ['-fecha_otorgamiento']

    def __str__(self):
        return f"Beca {self.tipo} — {self.estudiante.get_full_name()} ({self.periodo.nombre})"


class MetodoPago(models.Model):
    """Catálogo de métodos de pago (3FN)."""
    codigo = models.CharField(max_length=20, primary_key=True)
    nombre = models.CharField(max_length=50)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Método de pago'
        verbose_name_plural = 'Métodos de pago'
        ordering = ['orden']

    def __str__(self):
        return self.nombre


class EstadoPago(models.Model):
    """Catálogo de estados de pago (3FN)."""
    codigo = models.CharField(max_length=20, primary_key=True)
    nombre = models.CharField(max_length=50)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Estado de pago'
        verbose_name_plural = 'Estados de pago'
        ordering = ['orden']

    def __str__(self):
        return self.nombre


class Pago(models.Model):
    """Pago de matrícula del período: la matrícula solo queda confirmada
    del todo cuando el pago está aprobado. Incluye el recargo por mora
    (50% días 1-7, 100% días 8-15 después del fin de la ventana de
    matrícula) y el descuento de una beca activa, si la hay."""

    estudiante = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE, related_name='pagos',
        limit_choices_to={'rol': 'estudiante'}
    )
    periodo = models.ForeignKey(
        'cursos.PeriodoAcademico', on_delete=models.CASCADE, related_name='pagos'
    )
    monto_base = models.DecimalField(max_digits=10, decimal_places=2)
    porcentaje_recargo = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('0'))
    monto_recargo = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0'))
    monto_beca = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0'))
    monto_total = models.DecimalField(max_digits=10, decimal_places=2)
    metodo = models.ForeignKey(MetodoPago, on_delete=models.PROTECT, related_name='pagos')
    estado = models.ForeignKey(
        EstadoPago, on_delete=models.PROTECT, related_name='pagos', default='pendiente'
    )
    referencia = models.CharField(
        max_length=100, blank=True,
        help_text='Referencia/confirmación de la tarjeta, banco o billetera electrónica.'
    )
    comprobante = models.FileField(upload_to='pagos/', null=True, blank=True)
    fecha_pago = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Pago de matrícula'
        verbose_name_plural = 'Pagos de matrícula'
        unique_together = ['estudiante', 'periodo']
        ordering = ['-fecha_pago']

    def __str__(self):
        return f"Pago de {self.estudiante.get_full_name()} — {self.periodo.nombre}: {self.monto_total}"

    def get_estado_display(self):
        return self.estado.nombre if self.estado_id else ''

    def get_metodo_display(self):
        return self.metodo.nombre if self.metodo_id else ''
