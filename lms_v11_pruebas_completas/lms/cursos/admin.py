from django.contrib import admin
from .models import Curso, Matricula, PeriodoAcademico, EstadoMatricula


@admin.register(PeriodoAcademico)
class PeriodoAcademicoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'fecha_inicio', 'fecha_fin',
                     'fecha_inicio_matricula', 'fecha_fin_matricula', 'activo', 'cerrado']
    list_filter = ['activo', 'cerrado']


@admin.register(EstadoMatricula)
class EstadoMatriculaAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'orden']


@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'docente', 'periodo', 'creditos', 'activo', 'estudiantes_inscritos']
    list_filter = ['activo', 'periodo']
    search_fields = ['codigo', 'nombre']


@admin.register(Matricula)
class MatriculaAdmin(admin.ModelAdmin):
    list_display = ['estudiante', 'curso', 'fecha_matricula', 'estado', 'activa']
    list_filter = ['estado', 'activa', 'curso']
    search_fields = ['estudiante__username', 'curso__nombre']
