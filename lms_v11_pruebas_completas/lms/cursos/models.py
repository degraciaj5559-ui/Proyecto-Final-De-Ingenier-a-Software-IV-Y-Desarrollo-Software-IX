from django.db import models
from django.conf import settings


class PeriodoAcademico(models.Model):
    nombre = models.CharField(max_length=100)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    activo = models.BooleanField(default=True)
    # Ventana de matrícula (distinta del período de clases): fuera de estas
    # fechas no se permite armar/confirmar matrícula, salvo cita individual.
    fecha_inicio_matricula = models.DateField(
        null=True, blank=True,
        verbose_name='Inicio de matrícula',
        help_text='Fecha desde la que se abre la matrícula para este período.'
    )
    fecha_fin_matricula = models.DateField(
        null=True, blank=True,
        verbose_name='Fin de matrícula (sin recargo)',
        help_text='Último día de matrícula sin recargo por mora. Después de esta '
                   'fecha se aplica el recargo por matrícula tardía.'
    )
    dias_recargo_50 = models.PositiveSmallIntegerField(
        default=7,
        verbose_name='Días con recargo del 50%',
        help_text='Cantidad de días después del fin de matrícula en que se cobra 50% de recargo.'
    )
    dias_recargo_100 = models.PositiveSmallIntegerField(
        default=15,
        verbose_name='Días con recargo del 100%',
        help_text='Cantidad de días después del fin de matrícula (acumulado) en que se cobra 100%. '
                   'Después de este plazo ya no se permite matricular por mora.'
    )
    cerrado = models.BooleanField(
        default=False,
        verbose_name='Período cerrado',
        help_text='Si está marcado, ya no se permite editar Calificación ni Matrícula de este período.'
    )

    class Meta:
        verbose_name = 'Período Académico'
        verbose_name_plural = 'Períodos Académicos'
        ordering = ['-fecha_inicio']

    def __str__(self):
        return self.nombre


class Curso(models.Model):
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    creditos = models.PositiveIntegerField(default=3)
    docente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True, blank=True,
        related_name='cursos_docente',
        limit_choices_to={'rol': 'docente'}
    )
    periodo = models.ForeignKey(
        PeriodoAcademico, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='cursos'
    )
    # Nuevas relaciones académicas
    asignatura = models.ForeignKey(
        'academico.Asignatura', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='cursos'
    )
    grupo = models.ForeignKey(
        'academico.Grupo', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='cursos'
    )
    docente_nombre_manual = models.CharField(
        max_length=200, blank=True,
        help_text='Nombre libre del docente si no tiene cuenta en el sistema'
    )
    horario = models.CharField(max_length=200, blank=True,
        help_text='Texto libre, ej: L-Mi 7:00-8:30am')
    cupo_maximo = models.PositiveIntegerField(default=30)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Curso'
        verbose_name_plural = 'Cursos'
        ordering = ['nombre']

    def __str__(self):
        return f"{self.codigo} — {self.nombre}"

    def estudiantes_inscritos(self):
        return self.matriculas.filter(activa=True).count()

    def cupos_disponibles(self):
        return self.cupo_maximo - self.estudiantes_inscritos()


class EstadoMatricula(models.Model):
    """Catálogo de estados del proceso de matrícula (3FN): permite modelar
    el flujo tipo 'carrito' (armar horario) -> confirmada -> retirada, en
    vez de un único booleano 'activa'."""
    codigo = models.CharField(max_length=20, primary_key=True)
    nombre = models.CharField(max_length=50)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Estado de matrícula'
        verbose_name_plural = 'Estados de matrícula'
        ordering = ['orden']

    def __str__(self):
        return self.nombre


class Matricula(models.Model):
    estudiante = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE, related_name='matriculas',
        limit_choices_to={'rol': 'estudiante'}
    )
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE, related_name='matriculas')
    fecha_matricula = models.DateTimeField(auto_now_add=True)
    activa = models.BooleanField(
        default=True,
        help_text='Se mantiene por compatibilidad: True mientras el curso cuenta como '
                   'inscrito (carrito o confirmada) y False al retirarse.'
    )
    # Flujo tipo "carrito de horario" + retiro formal + trazabilidad de mora
    estado = models.ForeignKey(
        EstadoMatricula, on_delete=models.PROTECT,
        related_name='matriculas',
        default='carrito',
        verbose_name='Estado'
    )
    fecha_confirmacion = models.DateTimeField(
        null=True, blank=True,
        help_text='Momento en que la matrícula pasó de carrito a confirmada (con pago registrado).'
    )
    fecha_retiro = models.DateTimeField(null=True, blank=True)
    motivo_retiro = models.CharField(
        max_length=20, blank=True,
        choices=[('voluntario', 'Retiro voluntario'), ('justificada', 'Baja justificada/médica')],
        help_text='Distingue un retiro formal dentro de plazo de una simple desactivación.'
    )

    class Meta:
        verbose_name = 'Matrícula'
        verbose_name_plural = 'Matrículas'
        unique_together = ['estudiante', 'curso']
        ordering = ['-fecha_matricula']

    def __str__(self):
        return f"{self.estudiante.get_full_name()} — {self.curso.nombre}"

    def get_estado_display(self):
        return self.estado.nombre if self.estado_id else ''

    def confirmar(self):
        from django.utils import timezone
        self.estado_id = 'confirmada'
        self.activa = True
        self.fecha_confirmacion = timezone.now()
        self.save()

    def retirar(self, motivo='voluntario'):
        from django.utils import timezone
        self.estado_id = 'retirada'
        self.activa = False
        self.fecha_retiro = timezone.now()
        self.motivo_retiro = motivo
        self.save()
