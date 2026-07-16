from django.db import models


class Carrera(models.Model):
    codigo = models.CharField(max_length=10, unique=True)
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    perfil_academico = models.TextField(blank=True, verbose_name='Perfil académico del egresado')
    activa = models.BooleanField(default=True)
    facultad = models.ForeignKey(
        'facultades.Facultad',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='carreras',
        verbose_name='Facultad'
    )
    periodo = models.ForeignKey(
        'cursos.PeriodoAcademico',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='carreras',
        verbose_name='Período académico'
    )
    # Metadata administrativa real del plan de estudio (FUTP-SG-JRHA-04-1)
    total_creditos_oficial = models.PositiveSmallIntegerField(
        null=True, blank=True,
        help_text='Total de créditos declarado en el plan de estudio oficial (FUTP-SG-JRHA-04-1)'
    )
    vigente_desde_texto = models.CharField(
        max_length=150, blank=True,
        help_text='Período a partir del cual rige este plan de estudio (ej. "I Semestre de 2025")'
    )
    duracion_texto = models.CharField(
        max_length=150, blank=True,
        help_text='Duración oficial de la carrera cuando el plan la indica explícitamente'
    )
    titulo_intermedio_texto = models.CharField(
        max_length=300, blank=True,
        help_text='Título intermedio que otorga la carrera y en qué momento, si el plan lo contempla'
    )
    aprobacion_y_modificaciones_texto = models.TextField(
        blank=True,
        help_text='Historial real de aprobación y modificaciones del Consejo Académico, '
                  'tal como aparece impreso en el plan de estudio oficial'
    )
    requisitos_graduacion_texto = models.TextField(
        blank=True,
        help_text='Requisitos de graduación adicionales del plan (créditos electivos '
                  'mínimos, horas de pasantía, etc.), cuando el plan los declara aparte'
    )

    class Meta:
        verbose_name = 'Carrera'
        verbose_name_plural = 'Carreras'
        ordering = ['nombre']

    def __str__(self):
        return f"{self.codigo} — {self.nombre}"


class Anio(models.Model):
    ANIO_CHOICES = [
        (1, '1er Año'),
        (2, '2do Año'),
        (3, '3er Año'),
        (4, '4to Año'),
        (5, '5to Año'),
    ]
    numero = models.PositiveSmallIntegerField(choices=ANIO_CHOICES, unique=True)

    class Meta:
        verbose_name = 'Año'
        verbose_name_plural = 'Años'
        ordering = ['numero']

    def __str__(self):
        return self.get_numero_display()


class Turno(models.Model):
    """Catálogo de turnos (normalizado a 3FN: antes eran choices fijos
    en el CharField de Grupo)."""
    codigo = models.CharField(max_length=20, primary_key=True)
    nombre = models.CharField(max_length=50)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Turno'
        verbose_name_plural = 'Turnos'
        ordering = ['orden', 'nombre']

    def __str__(self):
        return self.nombre


class Grupo(models.Model):
    codigo = models.CharField(max_length=20, unique=True,
        help_text='Ej: 2GS241, 1IS101')
    carrera = models.ForeignKey(Carrera, on_delete=models.CASCADE, related_name='grupos')
    anio = models.ForeignKey(Anio, on_delete=models.CASCADE, related_name='grupos')
    turno = models.ForeignKey(
        Turno, on_delete=models.PROTECT,
        related_name='grupos',
        default='matutino',
        verbose_name='Turno'
    )
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Grupo'
        verbose_name_plural = 'Grupos'
        ordering = ['carrera', 'anio', 'codigo']

    def __str__(self):
        return f"{self.codigo} — {self.carrera.codigo} {self.anio}"

    def get_turno_display(self):
        """Compatibilidad: 'turno' pasó de CharField+choices a FK."""
        return self.turno.nombre if self.turno_id else ''


class Asignatura(models.Model):
    PERIODO_CHOICES = [
        ('primer_semestre', 'Primer Semestre'),
        ('segundo_semestre', 'Segundo Semestre'),
        ('verano', 'Verano'),
        ('anual', 'Anual (sin semestre definido)'),
    ]

    codigo = models.CharField(max_length=20)
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    creditos = models.PositiveSmallIntegerField(default=3)
    carrera = models.ForeignKey(Carrera, on_delete=models.CASCADE, related_name='asignaturas')
    anio = models.ForeignKey(Anio, on_delete=models.CASCADE, related_name='asignaturas')
    prerequisitos = models.ManyToManyField('self', blank=True, symmetrical=False,
        related_name='requisito_de')
    # Campos del plan de estudio real (UTP, FUTP-SG-JRHA-04-1)
    horas_clase = models.PositiveSmallIntegerField(
        default=0, help_text='Horas de clase semanales (columna "CLAS." del plan de estudio)')
    horas_laboratorio = models.PositiveSmallIntegerField(
        default=0, help_text='Horas de laboratorio semanales (columna "LAB." del plan de estudio)')
    requiere_pago_laboratorio = models.BooleanField(
        default=False, help_text='Marca "$$" en el plan de estudio: laboratorio con costo adicional')
    es_fundamental = models.BooleanField(
        default=False, help_text='Marca "**" en el plan de estudio: materia fundamental de la carrera')
    es_electiva = models.BooleanField(
        default=False, help_text='Marca "EE" en el plan de estudio: materia electiva')
    requisito_avance_texto = models.CharField(
        max_length=200, blank=True,
        help_text='Requisito de avance real del plan (ej. "Cursar segundo año"), '
                  'cuando no es una asignatura específica sino un avance de año.')
    periodo_tipo = models.CharField(
        max_length=20, choices=PERIODO_CHOICES, default='anual',
        help_text='En qué parte del año del plan de estudio se cursa (I/II Semestre o Verano)')
    casilla_generica_codigo = models.CharField(
        max_length=20, blank=True,
        help_text='Solo para opciones de catálogo (es_electiva=True): código de la casilla '
                  'genérica del plan de estudio que esta opción llena (p.ej. "0676", "0848", '
                  '"0863", "1178", "1752"). Necesario porque una misma carrera puede tener '
                  'varias casillas electivas distintas, cada una con su propio catálogo de '
                  'opciones (p.ej. Ing. Eléctrica separa "0848 Electivas de Esp. Área de '
                  'Potencia" de "0863 Optativa Complementaria" y de "1178 Asignaturas '
                  'Electivas", cada una con cursos distintos que no deben mezclarse).')

    class Meta:
        verbose_name = 'Asignatura'
        verbose_name_plural = 'Asignaturas'
        ordering = ['carrera', 'anio', 'nombre']
        constraints = [
            models.UniqueConstraint(fields=['carrera', 'codigo'], name='unico_codigo_por_carrera'),
        ]

    def __str__(self):
        return f"{self.codigo} — {self.nombre}"


class DiaSemana(models.Model):
    """Catálogo de días de la semana (normalizado a 3FN: antes eran
    choices fijos en el CharField de HorarioDia)."""
    codigo = models.CharField(max_length=10, primary_key=True)
    nombre = models.CharField(max_length=20)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Día de la semana'
        verbose_name_plural = 'Días de la semana'
        ordering = ['orden']

    def __str__(self):
        return self.nombre


class HorarioDia(models.Model):
    curso = models.ForeignKey('cursos.Curso', on_delete=models.CASCADE,
        related_name='horarios')
    dia = models.ForeignKey(
        DiaSemana, on_delete=models.PROTECT,
        related_name='horarios',
        verbose_name='Día'
    )
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    aula = models.CharField(max_length=50, blank=True)

    class Meta:
        verbose_name = 'Horario'
        verbose_name_plural = 'Horarios'
        ordering = ['dia__orden', 'hora_inicio']

    def __str__(self):
        return f"{self.curso} — {self.get_dia_display()} {self.hora_inicio:%H:%M}-{self.hora_fin:%H:%M}"

    def get_dia_display(self):
        """Compatibilidad: 'dia' pasó de CharField+choices a FK."""
        return self.dia.nombre if self.dia_id else ''
