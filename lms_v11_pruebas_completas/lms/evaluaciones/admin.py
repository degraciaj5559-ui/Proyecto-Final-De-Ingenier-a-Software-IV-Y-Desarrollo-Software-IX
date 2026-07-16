from django.contrib import admin
from .models import Evaluacion, Calificacion, TipoEvaluacion


@admin.register(TipoEvaluacion)
class TipoEvaluacionAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'orden']


@admin.register(Evaluacion)
class EvaluacionAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'curso', 'tipo', 'porcentaje', 'fecha_entrega']
    list_filter = ['tipo', 'curso']
    search_fields = ['titulo', 'curso__nombre']


@admin.register(Calificacion)
class CalificacionAdmin(admin.ModelAdmin):
    list_display = ['estudiante', 'evaluacion', 'nota', 'get_letra', 'fecha_registro']
    list_filter = ['evaluacion__curso']
    search_fields = ['estudiante__username', 'evaluacion__titulo']
