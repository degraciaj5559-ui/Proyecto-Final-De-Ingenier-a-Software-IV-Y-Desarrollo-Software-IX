from django.contrib import admin
from .models import (
    Tema, TipoRecurso, Recurso, ProgresoPaquete, TerminoGlosario,
    Rubrica, CriterioRubrica, CalificacionCriterio, SimilitudEntrega,
    Tarea, EstadoEntrega, EntregaTarea,
    Foro, Discusion, MensajeForo,
    Cuestionario, TipoPregunta, Pregunta, OpcionPregunta,
    IntentoCuestionario, RespuestaPregunta,
    TipoEvento, EventoCalendario,
    Conversacion, MensajePrivado, UltimaLectura,
    SesionAsistencia, EstadoAsistencia, RegistroAsistencia,
    Taller, EntregaTaller, AsignacionRevision, RevisionPar, CalificacionCriterioTaller,
    GrupoCurso, MiembroGrupoCurso,
    RequisitoAcceso,
    PlataformaVideo, SesionVirtual,
)


# ── Catálogos (3FN) ──
@admin.register(TipoRecurso)
class TipoRecursoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'icono_fa', 'orden']


@admin.register(EstadoEntrega)
class EstadoEntregaAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'orden']


@admin.register(TipoPregunta)
class TipoPreguntaAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'orden']


@admin.register(TipoEvento)
class TipoEventoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'color', 'orden']


@admin.register(EstadoAsistencia)
class EstadoAsistenciaAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'color', 'orden']


# ── Contenido ──
class RecursoInline(admin.TabularInline):
    model = Recurso
    extra = 1


@admin.register(Tema)
class TemaAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'curso', 'orden']
    list_filter = ['curso']
    inlines = [RecursoInline]


@admin.register(Recurso)
class RecursoAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'tema', 'tipo', 'fecha_publicacion']
    list_filter = ['tipo']


# ── Tareas ──
@admin.register(Tarea)
class TareaAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'curso', 'fecha_entrega', 'evaluacion']
    list_filter = ['curso']


@admin.register(EntregaTarea)
class EntregaTareaAdmin(admin.ModelAdmin):
    list_display = ['tarea', 'estudiante', 'estado', 'nota', 'fecha_entrega']
    list_filter = ['estado', 'tarea__curso']


# ── Foros ──
class DiscusionInline(admin.TabularInline):
    model = Discusion
    extra = 0


@admin.register(Foro)
class ForoAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'curso', 'fecha_creacion']
    inlines = [DiscusionInline]


@admin.register(Discusion)
class DiscusionAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'foro', 'fijado', 'cerrado']


@admin.register(MensajeForo)
class MensajeForoAdmin(admin.ModelAdmin):
    list_display = ['discusion', 'autor', 'fecha_creacion']


# ── Cuestionarios ──
class OpcionInline(admin.TabularInline):
    model = OpcionPregunta
    extra = 2


@admin.register(Pregunta)
class PreguntaAdmin(admin.ModelAdmin):
    list_display = ['texto', 'cuestionario', 'tipo', 'puntos']
    inlines = [OpcionInline]


class PreguntaInline(admin.StackedInline):
    model = Pregunta
    extra = 0


@admin.register(Cuestionario)
class CuestionarioAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'curso', 'publicado', 'intentos_permitidos', 'evaluacion']
    list_filter = ['curso', 'publicado']
    inlines = [PreguntaInline]


@admin.register(IntentoCuestionario)
class IntentoCuestionarioAdmin(admin.ModelAdmin):
    list_display = ['cuestionario', 'estudiante', 'numero_intento', 'nota', 'fecha_fin']


admin.site.register(RespuestaPregunta)


# ── Calendario ──
@admin.register(EventoCalendario)
class EventoCalendarioAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'curso', 'tipo', 'fecha_inicio']
    list_filter = ['tipo', 'curso']


# ── Mensajería ──
@admin.register(Conversacion)
class ConversacionAdmin(admin.ModelAdmin):
    list_display = ['id', 'fecha_creacion']
    filter_horizontal = ['participantes']


admin.site.register(MensajePrivado)
admin.site.register(UltimaLectura)


# ── Asistencia ──
class RegistroAsistenciaInline(admin.TabularInline):
    model = RegistroAsistencia
    extra = 0


@admin.register(SesionAsistencia)
class SesionAsistenciaAdmin(admin.ModelAdmin):
    list_display = ['curso', 'fecha', 'tema']
    list_filter = ['curso']
    inlines = [RegistroAsistenciaInline]


admin.site.register(RegistroAsistencia)


# ── Página HTML / SCORM-H5P / Glosario ──
admin.site.register(ProgresoPaquete)


@admin.register(TerminoGlosario)
class TerminoGlosarioAdmin(admin.ModelAdmin):
    list_display = ['termino', 'curso']
    search_fields = ['termino']


# ── Rúbricas ──
class CriterioInline(admin.TabularInline):
    model = CriterioRubrica
    extra = 2


@admin.register(Rubrica)
class RubricaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'curso']
    inlines = [CriterioInline]


admin.site.register(CalificacionCriterio)
admin.site.register(SimilitudEntrega)


# ── Talleres ──
@admin.register(Taller)
class TallerAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'curso', 'fecha_entrega', 'fecha_fin_revision']


admin.site.register(EntregaTaller)
admin.site.register(AsignacionRevision)
admin.site.register(RevisionPar)
admin.site.register(CalificacionCriterioTaller)


# ── Grupos del curso ──
class MiembroGrupoInline(admin.TabularInline):
    model = MiembroGrupoCurso
    extra = 1


@admin.register(GrupoCurso)
class GrupoCursoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'curso']
    inlines = [MiembroGrupoInline]


# ── Restricciones de acceso ──
admin.site.register(RequisitoAcceso)


# ── Videoconferencia ──
@admin.register(PlataformaVideo)
class PlataformaVideoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'icono_fa', 'orden']


@admin.register(SesionVirtual)
class SesionVirtualAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'curso', 'plataforma', 'fecha_hora']
    list_filter = ['plataforma', 'curso']
