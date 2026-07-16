from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType


# ══════════════════════════════════════════════════════════════════
# 1. CONTENIDO DEL CURSO — Temas (secciones) y Recursos
# ══════════════════════════════════════════════════════════════════

class Tema(models.Model):
    """Sección/semana dentro de un curso (como los 'Temas' de Moodle),
    contenedor de recursos y tareas."""
    curso = models.ForeignKey(
        'cursos.Curso', on_delete=models.CASCADE, related_name='temas'
    )
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    orden = models.PositiveSmallIntegerField(default=0)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Tema'
        verbose_name_plural = 'Temas'
        ordering = ['curso', 'orden', 'id']

    def __str__(self):
        return f"{self.curso.codigo} — {self.titulo}"


class TipoRecurso(models.Model):
    """Catálogo (3FN) de tipos de recurso de un tema."""
    codigo = models.CharField(max_length=20, primary_key=True)
    nombre = models.CharField(max_length=50)
    icono_fa = models.CharField(max_length=40, default='fa-file')
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Tipo de recurso'
        verbose_name_plural = 'Tipos de recurso'
        ordering = ['orden', 'nombre']

    def __str__(self):
        return self.nombre


class Recurso(models.Model):
    """Material de estudio dentro de un Tema: archivo, enlace o video."""
    tema = models.ForeignKey(Tema, on_delete=models.CASCADE, related_name='recursos')
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    tipo = models.ForeignKey(
        TipoRecurso, on_delete=models.PROTECT, related_name='recursos',
        default='archivo', verbose_name='Tipo'
    )
    archivo = models.FileField(upload_to='aula/recursos/', null=True, blank=True)
    url_externa = models.URLField(blank=True, verbose_name='Enlace externo')
    contenido_html = models.TextField(
        blank=True, verbose_name='Contenido de la página',
        help_text='Solo para tipo "Página": texto/HTML editado con el editor enriquecido.'
    )
    paquete_index_path = models.CharField(
        max_length=400, blank=True,
        help_text='Ruta (dentro de MEDIA) al index.html extraído de un paquete SCORM/H5P. Se completa automáticamente.'
    )
    orden = models.PositiveSmallIntegerField(default=0)
    publicado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name='recursos_publicados'
    )
    fecha_publicacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Recurso'
        verbose_name_plural = 'Recursos'
        ordering = ['tema', 'orden', 'id']

    def __str__(self):
        return self.titulo

    def get_tipo_display(self):
        return self.tipo.nombre if self.tipo_id else ''

    def extraer_paquete(self):
        """Descomprime un .zip SCORM/H5P subido en 'archivo' dentro de
        MEDIA_ROOT/aula/paquetes/<id>/ y ubica su index.html. Es un
        soporte simplificado (no implementa la API SCORM 1.2/2004
        completa ni el runtime xAPI de H5P): sirve el paquete como
        contenido embebido y captura su finalización/puntuación mediante
        un pequeño puente `postMessage` (ver ProgresoPaquete)."""
        import zipfile
        from pathlib import Path
        from django.conf import settings as dj_settings

        if not self.archivo or not self.archivo.name.lower().endswith('.zip'):
            return
        destino = Path(dj_settings.MEDIA_ROOT) / 'aula' / 'paquetes' / str(self.pk)
        destino.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(self.archivo.path) as zf:
            zf.extractall(destino)
        index = next(destino.rglob('index.html'), None) or next(destino.rglob('*.html'), None)
        if index:
            self.paquete_index_path = str(index.relative_to(dj_settings.MEDIA_ROOT))
            Recurso.objects.filter(pk=self.pk).update(paquete_index_path=self.paquete_index_path)


class ProgresoPaquete(models.Model):
    """Progreso de un estudiante dentro de un Recurso de tipo paquete
    interactivo (SCORM/H5P), reportado por el puente `postMessage` del
    lado del cliente."""
    recurso = models.ForeignKey(Recurso, on_delete=models.CASCADE, related_name='progresos')
    estudiante = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='progresos_paquete', limit_choices_to={'rol': 'estudiante'}
    )
    completado = models.BooleanField(default=False)
    puntuacion = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Progreso de paquete interactivo'
        verbose_name_plural = 'Progresos de paquete interactivo'
        unique_together = ['recurso', 'estudiante']

    def __str__(self):
        return f"{self.estudiante.get_full_name()} — {self.recurso.titulo}"


# ══════════════════════════════════════════════════════════════════
# 1.b GLOSARIO DEL CURSO
# ══════════════════════════════════════════════════════════════════

class TerminoGlosario(models.Model):
    curso = models.ForeignKey('cursos.Curso', on_delete=models.CASCADE, related_name='terminos_glosario')
    termino = models.CharField(max_length=150)
    definicion = models.TextField()
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='terminos_creados'
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Término de glosario'
        verbose_name_plural = 'Glosario'
        unique_together = ['curso', 'termino']
        ordering = ['termino']

    def __str__(self):
        return self.termino


# ══════════════════════════════════════════════════════════════════
# 1.c RÚBRICAS DE CALIFICACIÓN (reutilizables en Tareas y Talleres)
# ══════════════════════════════════════════════════════════════════

class Rubrica(models.Model):
    curso = models.ForeignKey('cursos.Curso', on_delete=models.CASCADE, related_name='rubricas')
    nombre = models.CharField(max_length=150)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='rubricas_creadas'
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Rúbrica'
        verbose_name_plural = 'Rúbricas'
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} ({self.curso.codigo})"

    def puntos_totales(self):
        return sum((c.puntos_maximos for c in self.criterios.all()), start=0)


class CriterioRubrica(models.Model):
    rubrica = models.ForeignKey(Rubrica, on_delete=models.CASCADE, related_name='criterios')
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True, help_text='Qué se espera para obtener el puntaje máximo.')
    puntos_maximos = models.DecimalField(max_digits=5, decimal_places=2, default=10)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Criterio de rúbrica'
        verbose_name_plural = 'Criterios de rúbrica'
        ordering = ['orden', 'id']

    def __str__(self):
        return self.nombre


# ══════════════════════════════════════════════════════════════════
# 2. TAREAS con entrega de archivos
# ══════════════════════════════════════════════════════════════════

class Tarea(models.Model):
    """Tarea/actividad de un curso. Puede vincularse opcionalmente a una
    Evaluacion existente (evaluaciones.Evaluacion) para que la nota de la
    entrega alimente directamente el sistema de calificaciones por
    porcentaje que ya existe, evitando duplicar esa lógica (3FN: la
    relación tarea-evaluación es 1 a 1 real, no un dato copiado)."""
    curso = models.ForeignKey('cursos.Curso', on_delete=models.CASCADE, related_name='tareas')
    tema = models.ForeignKey(
        Tema, on_delete=models.SET_NULL, null=True, blank=True, related_name='tareas'
    )
    evaluacion = models.OneToOneField(
        'evaluaciones.Evaluacion', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='tarea_aula_virtual',
        help_text='Opcional: si se vincula, la nota de cada entrega se refleja como '
                   'Calificación de esta Evaluación (mismo % del curso).'
    )
    titulo = models.CharField(max_length=200)
    instrucciones = models.TextField(blank=True)
    archivo_adjunto = models.FileField(
        upload_to='aula/tareas/', null=True, blank=True,
        help_text='Consigna o material de apoyo para la tarea (opcional).'
    )
    puntos_maximos = models.DecimalField(
        max_digits=5, decimal_places=2, default=100,
        help_text='Solo se usa si la tarea NO está vinculada a una Evaluación.'
    )
    rubrica = models.ForeignKey(
        Rubrica, on_delete=models.SET_NULL, null=True, blank=True, related_name='tareas',
        help_text='Opcional: calificar con criterios ponderados en vez de una nota simple.'
    )
    fecha_publicacion = models.DateTimeField(auto_now_add=True)
    fecha_entrega = models.DateTimeField(verbose_name='Fecha límite de entrega')
    permite_entrega_tardia = models.BooleanField(default=True)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name='tareas_creadas'
    )

    class Meta:
        verbose_name = 'Tarea'
        verbose_name_plural = 'Tareas'
        ordering = ['fecha_entrega']

    def __str__(self):
        return f"{self.curso.codigo} — {self.titulo}"

    def vencida(self):
        return timezone.now() > self.fecha_entrega

    def total_entregas(self):
        return self.entregas.count()

    def total_calificadas(self):
        return self.entregas.filter(estado_id='calificada').count()


class EstadoEntrega(models.Model):
    codigo = models.CharField(max_length=20, primary_key=True)
    nombre = models.CharField(max_length=50)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Estado de entrega'
        verbose_name_plural = 'Estados de entrega'
        ordering = ['orden']

    def __str__(self):
        return self.nombre


class EntregaTarea(models.Model):
    tarea = models.ForeignKey(Tarea, on_delete=models.CASCADE, related_name='entregas')
    estudiante = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='entregas_tareas', limit_choices_to={'rol': 'estudiante'}
    )
    archivo = models.FileField(upload_to='aula/entregas/')
    comentario_estudiante = models.TextField(blank=True)
    fecha_entrega = models.DateTimeField(auto_now_add=True)
    estado = models.ForeignKey(
        EstadoEntrega, on_delete=models.PROTECT, related_name='entregas',
        default='entregada', verbose_name='Estado'
    )
    nota = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    comentario_docente = models.TextField(blank=True)
    fecha_calificacion = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Entrega de tarea'
        verbose_name_plural = 'Entregas de tareas'
        unique_together = ['tarea', 'estudiante']
        ordering = ['-fecha_entrega']

    def __str__(self):
        return f"{self.estudiante.get_full_name()} — {self.tarea.titulo}"

    def get_estado_display(self):
        return self.estado.nombre if self.estado_id else ''

    def es_tardia(self):
        return self.fecha_entrega > self.tarea.fecha_entrega

    def calificar(self, nota, comentario=''):
        """Registra la nota y, si la tarea está vinculada a una Evaluación,
        sincroniza automáticamente con evaluaciones.Calificacion para no
        duplicar el dato en dos tablas independientes."""
        self.nota = nota
        self.comentario_docente = comentario
        self.estado_id = 'calificada'
        self.fecha_calificacion = timezone.now()
        self.save()

        if self.tarea.evaluacion_id:
            from evaluaciones.models import Calificacion
            Calificacion.objects.update_or_create(
                evaluacion=self.tarea.evaluacion,
                estudiante=self.estudiante,
                defaults={'nota': nota, 'comentario': comentario},
            )

    def calificar_con_rubrica(self, puntos_por_criterio, comentario=''):
        """puntos_por_criterio: dict {criterio_id: puntos_obtenidos}.
        Guarda cada criterio y calcula la nota final como % del total de
        la rúbrica (0-100), reutilizando `calificar()` para no duplicar
        la lógica de sincronización con Evaluacion."""
        rubrica = self.tarea.rubrica
        total_max = rubrica.puntos_totales() or 1
        obtenidos = 0
        for criterio in rubrica.criterios.all():
            puntos = puntos_por_criterio.get(criterio.id, 0)
            CalificacionCriterio.objects.update_or_create(
                entrega=self, criterio=criterio,
                defaults={'puntos_obtenidos': puntos}
            )
            obtenidos += float(puntos)
        nota_final = round((obtenidos / float(total_max)) * 100, 2)
        self.calificar(nota_final, comentario)
        return nota_final


class CalificacionCriterio(models.Model):
    """Puntaje otorgado a una entrega en un criterio puntual de la
    rúbrica vinculada a la tarea (evita repetir la nota final en varias
    tablas: EntregaTarea.nota se recalcula sumando estas filas)."""
    entrega = models.ForeignKey(EntregaTarea, on_delete=models.CASCADE, related_name='calificaciones_criterio')
    criterio = models.ForeignKey(CriterioRubrica, on_delete=models.CASCADE, related_name='calificaciones')
    puntos_obtenidos = models.DecimalField(max_digits=5, decimal_places=2)
    comentario = models.CharField(max_length=300, blank=True)

    class Meta:
        verbose_name = 'Calificación de criterio'
        verbose_name_plural = 'Calificaciones de criterio'
        unique_together = ['entrega', 'criterio']

    def __str__(self):
        return f"{self.entrega} — {self.criterio.nombre}: {self.puntos_obtenidos}"


class SimilitudEntrega(models.Model):
    """Resultado de comparar el texto de dos entregas de la misma tarea
    (similitud local entre lo entregado por los estudiantes del curso,
    calculada con difflib; no es un motor de detección de plagio contra
    internet, sino un apoyo rápido para que el docente revise coincidencias
    sospechosas entre compañeros)."""
    tarea = models.ForeignKey(Tarea, on_delete=models.CASCADE, related_name='similitudes')
    entrega_a = models.ForeignKey(EntregaTarea, on_delete=models.CASCADE, related_name='similitudes_como_a')
    entrega_b = models.ForeignKey(EntregaTarea, on_delete=models.CASCADE, related_name='similitudes_como_b')
    porcentaje = models.DecimalField(max_digits=5, decimal_places=2)
    fecha_calculo = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Similitud entre entregas'
        verbose_name_plural = 'Similitudes entre entregas'
        unique_together = ['entrega_a', 'entrega_b']
        ordering = ['-porcentaje']

    def __str__(self):
        return f"{self.entrega_a_id} vs {self.entrega_b_id}: {self.porcentaje}%"


# ══════════════════════════════════════════════════════════════════
# 3. FOROS DE DISCUSIÓN
# ══════════════════════════════════════════════════════════════════

class Foro(models.Model):
    curso = models.ForeignKey('cursos.Curso', on_delete=models.CASCADE, related_name='foros')
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='foros_creados'
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Foro'
        verbose_name_plural = 'Foros'
        ordering = ['-fecha_creacion']

    def __str__(self):
        return f"{self.curso.codigo} — {self.titulo}"

    def total_discusiones(self):
        return self.discusiones.count()


class Discusion(models.Model):
    foro = models.ForeignKey(Foro, on_delete=models.CASCADE, related_name='discusiones')
    titulo = models.CharField(max_length=200)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='discusiones_creadas'
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fijado = models.BooleanField(default=False, verbose_name='Fijado (destacado)')
    cerrado = models.BooleanField(default=False, verbose_name='Cerrado a nuevas respuestas')

    class Meta:
        verbose_name = 'Discusión'
        verbose_name_plural = 'Discusiones'
        ordering = ['-fijado', '-fecha_creacion']

    def __str__(self):
        return self.titulo

    def total_respuestas(self):
        return self.mensajes.count()

    def ultima_actividad(self):
        ultimo = self.mensajes.order_by('-fecha_creacion').first()
        return ultimo.fecha_creacion if ultimo else self.fecha_creacion


class MensajeForo(models.Model):
    discusion = models.ForeignKey(Discusion, on_delete=models.CASCADE, related_name='mensajes')
    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='mensajes_foro'
    )
    contenido = models.TextField()
    respuesta_a = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True, related_name='respuestas'
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Mensaje de foro'
        verbose_name_plural = 'Mensajes de foro'
        ordering = ['fecha_creacion']

    def __str__(self):
        return f"{self.autor} en {self.discusion}"


# ══════════════════════════════════════════════════════════════════
# 4. CUESTIONARIOS EN LÍNEA (autocalificados)
# ══════════════════════════════════════════════════════════════════

class Cuestionario(models.Model):
    curso = models.ForeignKey('cursos.Curso', on_delete=models.CASCADE, related_name='cuestionarios')
    tema = models.ForeignKey(
        Tema, on_delete=models.SET_NULL, null=True, blank=True, related_name='cuestionarios'
    )
    evaluacion = models.OneToOneField(
        'evaluaciones.Evaluacion', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='cuestionario_aula_virtual',
        help_text='Opcional: si se vincula, la nota del mejor intento se refleja como '
                   'Calificación de esta Evaluación.'
    )
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    fecha_inicio = models.DateTimeField(null=True, blank=True)
    fecha_fin = models.DateTimeField(null=True, blank=True)
    tiempo_limite_minutos = models.PositiveIntegerField(null=True, blank=True)
    intentos_permitidos = models.PositiveSmallIntegerField(default=1)
    publicado = models.BooleanField(default=False)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='cuestionarios_creados'
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Cuestionario'
        verbose_name_plural = 'Cuestionarios'
        ordering = ['-fecha_creacion']

    def __str__(self):
        return f"{self.curso.codigo} — {self.titulo}"

    def puntos_totales(self):
        return sum((p.puntos for p in self.preguntas.all()), start=0)

    def disponible_ahora(self):
        ahora = timezone.now()
        if self.fecha_inicio and ahora < self.fecha_inicio:
            return False
        if self.fecha_fin and ahora > self.fecha_fin:
            return False
        return self.publicado

    def intentos_de(self, estudiante):
        return self.intentos.filter(estudiante=estudiante).count()

    def mejor_intento_de(self, estudiante):
        return self.intentos.filter(estudiante=estudiante, fecha_fin__isnull=False).order_by('-nota').first()


class TipoPregunta(models.Model):
    codigo = models.CharField(max_length=20, primary_key=True)
    nombre = models.CharField(max_length=50)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Tipo de pregunta'
        verbose_name_plural = 'Tipos de pregunta'
        ordering = ['orden']

    def __str__(self):
        return self.nombre


class Pregunta(models.Model):
    cuestionario = models.ForeignKey(Cuestionario, on_delete=models.CASCADE, related_name='preguntas')
    texto = models.TextField()
    tipo = models.ForeignKey(
        TipoPregunta, on_delete=models.PROTECT, related_name='preguntas',
        default='opcion_multiple', verbose_name='Tipo'
    )
    puntos = models.DecimalField(max_digits=5, decimal_places=2, default=1)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Pregunta'
        verbose_name_plural = 'Preguntas'
        ordering = ['orden', 'id']

    def __str__(self):
        return self.texto[:60]

    def get_tipo_display(self):
        return self.tipo.nombre if self.tipo_id else ''


class OpcionPregunta(models.Model):
    pregunta = models.ForeignKey(Pregunta, on_delete=models.CASCADE, related_name='opciones')
    texto = models.CharField(max_length=300)
    es_correcta = models.BooleanField(default=False)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Opción de pregunta'
        verbose_name_plural = 'Opciones de pregunta'
        ordering = ['orden', 'id']

    def __str__(self):
        return self.texto


class IntentoCuestionario(models.Model):
    cuestionario = models.ForeignKey(Cuestionario, on_delete=models.CASCADE, related_name='intentos')
    estudiante = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='intentos_cuestionario', limit_choices_to={'rol': 'estudiante'}
    )
    numero_intento = models.PositiveSmallIntegerField(default=1)
    fecha_inicio = models.DateTimeField(auto_now_add=True)
    fecha_fin = models.DateTimeField(null=True, blank=True)
    nota = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )

    class Meta:
        verbose_name = 'Intento de cuestionario'
        verbose_name_plural = 'Intentos de cuestionario'
        unique_together = ['cuestionario', 'estudiante', 'numero_intento']
        ordering = ['-fecha_inicio']

    def __str__(self):
        return f"{self.estudiante.get_full_name()} — {self.cuestionario.titulo} (#{self.numero_intento})"

    def finalizar(self):
        """Autocalifica el intento comparando cada respuesta con la opción
        marcada como correcta, y sincroniza con Calificacion si aplica."""
        total_puntos = self.cuestionario.puntos_totales() or 1
        obtenidos = 0
        for respuesta in self.respuestas.select_related('pregunta', 'opcion_seleccionada'):
            if respuesta.opcion_seleccionada_id and respuesta.opcion_seleccionada.es_correcta:
                obtenidos += float(respuesta.pregunta.puntos)
        self.nota = round((obtenidos / float(total_puntos)) * 100, 2)
        self.fecha_fin = timezone.now()
        self.save()

        cuestionario = self.cuestionario
        if cuestionario.evaluacion_id:
            mejor = cuestionario.mejor_intento_de(self.estudiante)
            if mejor and (mejor.pk == self.pk or self.nota >= mejor.nota):
                from evaluaciones.models import Calificacion
                Calificacion.objects.update_or_create(
                    evaluacion=cuestionario.evaluacion,
                    estudiante=self.estudiante,
                    defaults={'nota': self.nota, 'comentario': 'Autocalificado (cuestionario en línea)'},
                )
        return self.nota


class RespuestaPregunta(models.Model):
    intento = models.ForeignKey(IntentoCuestionario, on_delete=models.CASCADE, related_name='respuestas')
    pregunta = models.ForeignKey(Pregunta, on_delete=models.CASCADE, related_name='respuestas')
    opcion_seleccionada = models.ForeignKey(
        OpcionPregunta, on_delete=models.SET_NULL, null=True, blank=True, related_name='respuestas'
    )

    class Meta:
        verbose_name = 'Respuesta'
        verbose_name_plural = 'Respuestas'
        unique_together = ['intento', 'pregunta']

    def __str__(self):
        return f"Intento {self.intento_id} — Pregunta {self.pregunta_id}"


# ══════════════════════════════════════════════════════════════════
# 5. CALENDARIO
# ══════════════════════════════════════════════════════════════════

class TipoEvento(models.Model):
    codigo = models.CharField(max_length=20, primary_key=True)
    nombre = models.CharField(max_length=50)
    color = models.CharField(max_length=20, default='#3b82f6')
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Tipo de evento'
        verbose_name_plural = 'Tipos de evento'
        ordering = ['orden']

    def __str__(self):
        return self.nombre


class EventoCalendario(models.Model):
    """Eventos creados manualmente (institucionales, de curso o personales).
    Las fechas límite de Tareas y Cuestionarios NO se duplican aquí: se
    combinan en tiempo de consulta en la vista de calendario para no crear
    una dependencia de datos redundante (mismo criterio de 3FN del resto
    del proyecto)."""
    curso = models.ForeignKey(
        'cursos.Curso', on_delete=models.CASCADE, null=True, blank=True,
        related_name='eventos', help_text='Vacío = evento personal o institucional.'
    )
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='eventos_creados'
    )
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    tipo = models.ForeignKey(
        TipoEvento, on_delete=models.PROTECT, related_name='eventos',
        default='personal', verbose_name='Tipo'
    )
    fecha_inicio = models.DateTimeField()
    fecha_fin = models.DateTimeField(null=True, blank=True)
    todo_el_dia = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Evento de calendario'
        verbose_name_plural = 'Eventos de calendario'
        ordering = ['fecha_inicio']

    def __str__(self):
        return self.titulo

    def get_tipo_display(self):
        return self.tipo.nombre if self.tipo_id else ''


# ══════════════════════════════════════════════════════════════════
# 6. MENSAJERÍA INTERNA
# ══════════════════════════════════════════════════════════════════

class Conversacion(models.Model):
    participantes = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name='conversaciones'
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Conversación'
        verbose_name_plural = 'Conversaciones'
        ordering = ['-fecha_creacion']

    def __str__(self):
        nombres = ', '.join(p.get_full_name() or p.username for p in self.participantes.all())
        return f"Conversación: {nombres}"

    def ultimo_mensaje(self):
        return self.mensajes.order_by('-fecha_envio').first()

    def no_leidos_para(self, usuario):
        lectura = self.lecturas.filter(usuario=usuario).first()
        qs = self.mensajes.exclude(remitente=usuario)
        if lectura:
            qs = qs.filter(fecha_envio__gt=lectura.fecha_lectura)
        return qs.count()

    def marcar_leida(self, usuario):
        UltimaLectura.objects.update_or_create(
            conversacion=self, usuario=usuario,
            defaults={'fecha_lectura': timezone.now()}
        )


class MensajePrivado(models.Model):
    conversacion = models.ForeignKey(Conversacion, on_delete=models.CASCADE, related_name='mensajes')
    remitente = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='mensajes_enviados'
    )
    contenido = models.TextField()
    fecha_envio = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Mensaje privado'
        verbose_name_plural = 'Mensajes privados'
        ordering = ['fecha_envio']

    def __str__(self):
        return f"{self.remitente} — {self.contenido[:40]}"


class UltimaLectura(models.Model):
    """Marca de tiempo por usuario/conversación (evita crear una fila de
    'leído' por cada mensaje y cada participante, lo cual sí sería
    redundante; con una sola fecha por usuario basta para calcular
    mensajes no leídos)."""
    conversacion = models.ForeignKey(Conversacion, on_delete=models.CASCADE, related_name='lecturas')
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='lecturas_conversacion'
    )
    fecha_lectura = models.DateTimeField()

    class Meta:
        verbose_name = 'Última lectura'
        verbose_name_plural = 'Últimas lecturas'
        unique_together = ['conversacion', 'usuario']


# ══════════════════════════════════════════════════════════════════
# 7. ASISTENCIA
# ══════════════════════════════════════════════════════════════════

class SesionAsistencia(models.Model):
    curso = models.ForeignKey('cursos.Curso', on_delete=models.CASCADE, related_name='sesiones_asistencia')
    fecha = models.DateField()
    tema = models.ForeignKey(
        Tema, on_delete=models.SET_NULL, null=True, blank=True, related_name='sesiones_asistencia'
    )
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='sesiones_creadas'
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Sesión de asistencia'
        verbose_name_plural = 'Sesiones de asistencia'
        unique_together = ['curso', 'fecha']
        ordering = ['-fecha']

    def __str__(self):
        return f"{self.curso.codigo} — {self.fecha}"

    def resumen(self):
        registros = self.registros.select_related('estado')
        total = registros.count()
        presentes = registros.filter(estado_id='presente').count()
        return {'total': total, 'presentes': presentes}


class EstadoAsistencia(models.Model):
    codigo = models.CharField(max_length=20, primary_key=True)
    nombre = models.CharField(max_length=50)
    color = models.CharField(max_length=20, default='#22c55e')
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Estado de asistencia'
        verbose_name_plural = 'Estados de asistencia'
        ordering = ['orden']

    def __str__(self):
        return self.nombre


class RegistroAsistencia(models.Model):
    sesion = models.ForeignKey(SesionAsistencia, on_delete=models.CASCADE, related_name='registros')
    estudiante = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='registros_asistencia', limit_choices_to={'rol': 'estudiante'}
    )
    estado = models.ForeignKey(
        EstadoAsistencia, on_delete=models.PROTECT, related_name='registros',
        default='presente', verbose_name='Estado'
    )
    observacion = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = 'Registro de asistencia'
        verbose_name_plural = 'Registros de asistencia'
        unique_together = ['sesion', 'estudiante']
        ordering = ['estudiante__first_name']

    def __str__(self):
        return f"{self.estudiante.get_full_name()} — {self.sesion} — {self.estado}"

    def get_estado_display(self):
        return self.estado.nombre if self.estado_id else ''


# ══════════════════════════════════════════════════════════════════
# 8. TALLERES — evaluación por pares (workshop)
# ══════════════════════════════════════════════════════════════════

class Taller(models.Model):
    """Versión simplificada del módulo 'Taller' de Moodle: el docente
    publica una consigna, los estudiantes entregan, y luego cada entrega
    es revisada por varios compañeros (no por el docente) usando una
    Rúbrica. La nota final del estudiante es el promedio de las
    revisiones recibidas, con opción de que el docente la ajuste."""
    curso = models.ForeignKey('cursos.Curso', on_delete=models.CASCADE, related_name='talleres')
    tema = models.ForeignKey(Tema, on_delete=models.SET_NULL, null=True, blank=True, related_name='talleres')
    evaluacion = models.OneToOneField(
        'evaluaciones.Evaluacion', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='taller_aula_virtual'
    )
    rubrica = models.ForeignKey(Rubrica, on_delete=models.PROTECT, related_name='talleres')
    titulo = models.CharField(max_length=200)
    instrucciones = models.TextField(blank=True)
    fecha_entrega = models.DateTimeField(verbose_name='Fecha límite de entrega')
    fecha_fin_revision = models.DateTimeField(verbose_name='Fecha límite de revisión entre pares')
    revisiones_por_estudiante = models.PositiveSmallIntegerField(default=2)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='talleres_creados'
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Taller (evaluación por pares)'
        verbose_name_plural = 'Talleres (evaluación por pares)'
        ordering = ['-fecha_creacion']

    def __str__(self):
        return f"{self.curso.codigo} — {self.titulo}"

    def fase_entrega_abierta(self):
        return timezone.now() <= self.fecha_entrega

    def fase_revision_abierta(self):
        return self.fecha_entrega < timezone.now() <= self.fecha_fin_revision


class EntregaTaller(models.Model):
    taller = models.ForeignKey(Taller, on_delete=models.CASCADE, related_name='entregas')
    estudiante = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='entregas_taller', limit_choices_to={'rol': 'estudiante'}
    )
    archivo = models.FileField(upload_to='aula/talleres/', null=True, blank=True)
    texto = models.TextField(blank=True)
    fecha_entrega = models.DateTimeField(auto_now_add=True)
    nota_docente = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        help_text='Si el docente la define, reemplaza el promedio de pares.'
    )

    class Meta:
        verbose_name = 'Entrega de taller'
        verbose_name_plural = 'Entregas de taller'
        unique_together = ['taller', 'estudiante']

    def __str__(self):
        return f"{self.estudiante.get_full_name()} — {self.taller.titulo}"

    def nota_final(self):
        if self.nota_docente is not None:
            return self.nota_docente
        revisiones = RevisionPar.objects.filter(asignacion__entrega=self, completada=True)
        if not revisiones.exists():
            return None
        total = sum(float(r.nota_calculada()) for r in revisiones)
        return round(total / revisiones.count(), 2)


class AsignacionRevision(models.Model):
    """Quién debe revisar la entrega de quién (generado aleatoriamente
    por el docente, excluyendo la propia entrega)."""
    taller = models.ForeignKey(Taller, on_delete=models.CASCADE, related_name='asignaciones')
    revisor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='revisiones_asignadas', limit_choices_to={'rol': 'estudiante'}
    )
    entrega = models.ForeignKey(EntregaTaller, on_delete=models.CASCADE, related_name='asignaciones_revision')

    class Meta:
        verbose_name = 'Asignación de revisión'
        verbose_name_plural = 'Asignaciones de revisión'
        unique_together = ['taller', 'revisor', 'entrega']

    def __str__(self):
        return f"{self.revisor.get_full_name()} revisa a {self.entrega.estudiante.get_full_name()}"

    def completada(self):
        return RevisionPar.objects.filter(asignacion=self, completada=True).exists()


class RevisionPar(models.Model):
    asignacion = models.OneToOneField(AsignacionRevision, on_delete=models.CASCADE, related_name='revision')
    comentario_general = models.TextField(blank=True)
    completada = models.BooleanField(default=False)
    fecha = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Revisión entre pares'
        verbose_name_plural = 'Revisiones entre pares'

    def __str__(self):
        return f"Revisión de {self.asignacion}"

    def nota_calculada(self):
        total_max = self.asignacion.taller.rubrica.puntos_totales() or 1
        obtenidos = sum(float(c.puntos_obtenidos) for c in self.calificaciones_criterio.all())
        return round((obtenidos / float(total_max)) * 100, 2)


class CalificacionCriterioTaller(models.Model):
    revision = models.ForeignKey(RevisionPar, on_delete=models.CASCADE, related_name='calificaciones_criterio')
    criterio = models.ForeignKey(CriterioRubrica, on_delete=models.CASCADE, related_name='calificaciones_taller')
    puntos_obtenidos = models.DecimalField(max_digits=5, decimal_places=2)
    comentario = models.CharField(max_length=300, blank=True)

    class Meta:
        verbose_name = 'Calificación de criterio (taller)'
        verbose_name_plural = 'Calificaciones de criterio (taller)'
        unique_together = ['revision', 'criterio']


# ══════════════════════════════════════════════════════════════════
# 9. GRUPOS/EQUIPOS DENTRO DEL CURSO
# ══════════════════════════════════════════════════════════════════

class GrupoCurso(models.Model):
    """Equipos de trabajo dentro de un curso — distinto del Grupo
    académico institucional (academico.Grupo, que es la sección/paralelo
    oficial). Sirve para organizar trabajo colaborativo puntual."""
    curso = models.ForeignKey('cursos.Curso', on_delete=models.CASCADE, related_name='grupos_curso')
    nombre = models.CharField(max_length=100)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='grupos_curso_creados'
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Grupo del curso'
        verbose_name_plural = 'Grupos del curso'
        unique_together = ['curso', 'nombre']
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} ({self.curso.codigo})"


class MiembroGrupoCurso(models.Model):
    grupo = models.ForeignKey(GrupoCurso, on_delete=models.CASCADE, related_name='miembros')
    estudiante = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='grupos_curso', limit_choices_to={'rol': 'estudiante'}
    )

    class Meta:
        verbose_name = 'Miembro de grupo'
        verbose_name_plural = 'Miembros de grupo'
        unique_together = ['grupo', 'estudiante']

    def __str__(self):
        return f"{self.estudiante.get_full_name()} en {self.grupo.nombre}"


# ══════════════════════════════════════════════════════════════════
# 10. RESTRICCIONES DE ACCESO CONDICIONADAS
# ══════════════════════════════════════════════════════════════════

class RequisitoAcceso(models.Model):
    """Condición de acceso genérica aplicable a un Tema, Recurso, Tarea
    o Cuestionario ('ver esto solo si aprobó tal Cuestionario con tal
    nota mínima'). Se modela con una relación genérica (content_type +
    object_id) para no crear una tabla de requisitos repetida por cada
    tipo de contenido — es la única forma correcta en 3FN de expresar
    'esto puede aplicar a varias tablas distintas' sin duplicar columnas."""
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    objeto = GenericForeignKey('content_type', 'object_id')

    cuestionario_requisito = models.ForeignKey(
        Cuestionario, on_delete=models.CASCADE, related_name='requisitos_de_acceso'
    )
    nota_minima = models.DecimalField(max_digits=5, decimal_places=2, default=60)

    class Meta:
        verbose_name = 'Requisito de acceso'
        verbose_name_plural = 'Requisitos de acceso'
        unique_together = ['content_type', 'object_id', 'cuestionario_requisito']

    def __str__(self):
        return f"{self.objeto} requiere {self.cuestionario_requisito} >= {self.nota_minima}"

    def cumplido_por(self, estudiante):
        mejor = self.cuestionario_requisito.mejor_intento_de(estudiante)
        return bool(mejor and mejor.nota is not None and mejor.nota >= self.nota_minima)


def requisitos_de(objeto):
    ct = ContentType.objects.get_for_model(objeto)
    return RequisitoAcceso.objects.filter(content_type=ct, object_id=objeto.pk).select_related('cuestionario_requisito')


def usuario_cumple_requisitos(usuario, objeto):
    """True si no hay requisitos, o si el usuario los cumple todos."""
    if not usuario.is_estudiante():
        return True
    for req in requisitos_de(objeto):
        if not req.cumplido_por(usuario):
            return False
    return True


# ══════════════════════════════════════════════════════════════════
# 11. VIDEOCONFERENCIA INTEGRADA (por enlace)
# ══════════════════════════════════════════════════════════════════

class PlataformaVideo(models.Model):
    codigo = models.CharField(max_length=20, primary_key=True)
    nombre = models.CharField(max_length=50)
    icono_fa = models.CharField(max_length=40, default='fa-video')
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Plataforma de videoconferencia'
        verbose_name_plural = 'Plataformas de videoconferencia'
        ordering = ['orden']

    def __str__(self):
        return self.nombre


class SesionVirtual(models.Model):
    """Clase o reunión en línea programada. En esta versión el enlace de
    la reunión lo pega el docente (Zoom/Meet/Teams/otro): no se
    aprovisiona automáticamente vía API porque eso requiere credenciales
    OAuth propias de cada institución, fuera del alcance de este
    proyecto. Aparece integrada en el calendario del curso y notifica a
    los matriculados igual que el resto del contenido."""
    curso = models.ForeignKey('cursos.Curso', on_delete=models.CASCADE, related_name='sesiones_virtuales')
    tema = models.ForeignKey(
        Tema, on_delete=models.SET_NULL, null=True, blank=True, related_name='sesiones_virtuales'
    )
    plataforma = models.ForeignKey(
        PlataformaVideo, on_delete=models.PROTECT, related_name='sesiones', default='otro'
    )
    titulo = models.CharField(max_length=200)
    url_reunion = models.URLField(verbose_name='Enlace de la reunión')
    fecha_hora = models.DateTimeField()
    duracion_minutos = models.PositiveIntegerField(default=60)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='sesiones_virtuales_creadas'
    )

    class Meta:
        verbose_name = 'Sesión virtual'
        verbose_name_plural = 'Sesiones virtuales'
        ordering = ['fecha_hora']

    def __str__(self):
        return f"{self.curso.codigo} — {self.titulo} ({self.fecha_hora:%d/%m %H:%M})"

    def get_plataforma_display(self):
        return self.plataforma.nombre if self.plataforma_id else ''
