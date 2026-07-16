from django.contrib import admin
from .models import Carrera, Anio, Grupo, Asignatura, HorarioDia, Turno, DiaSemana


@admin.register(Turno)
class TurnoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'orden']


@admin.register(DiaSemana)
class DiaSemanaAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'orden']


@admin.register(Carrera)
class CarreraAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'activa', 'total_creditos_oficial', 'vigente_desde_texto']
    search_fields = ['codigo', 'nombre']
    fieldsets = (
        (None, {
            'fields': ('codigo', 'nombre', 'descripcion', 'perfil_academico', 'activa',
                       'facultad', 'periodo')
        }),
        ('Datos oficiales del plan de estudio (FUTP-SG-JRHA-04-1)', {
            'fields': ('total_creditos_oficial', 'vigente_desde_texto', 'duracion_texto',
                       'titulo_intermedio_texto', 'requisitos_graduacion_texto',
                       'aprobacion_y_modificaciones_texto')
        }),
    )


@admin.register(Anio)
class AnioAdmin(admin.ModelAdmin):
    list_display = ['numero', '__str__']


@admin.register(Grupo)
class GrupoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'carrera', 'anio', 'turno', 'activo']
    list_filter = ['carrera', 'anio', 'turno', 'activo']
    search_fields = ['codigo']


@admin.register(Asignatura)
class AsignaturaAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'carrera', 'anio', 'creditos']
    list_filter = ['carrera', 'anio']
    search_fields = ['codigo', 'nombre']


@admin.register(HorarioDia)
class HorarioDiaAdmin(admin.ModelAdmin):
    list_display = ['curso', 'dia', 'hora_inicio', 'hora_fin', 'aula']
    list_filter = ['dia']
