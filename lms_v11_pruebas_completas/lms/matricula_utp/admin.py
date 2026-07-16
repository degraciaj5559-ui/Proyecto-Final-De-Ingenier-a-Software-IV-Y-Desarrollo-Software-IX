from django.contrib import admin
from .models import CitaMatricula, TipoBeca, Beca, MetodoPago, EstadoPago, Pago


@admin.register(CitaMatricula)
class CitaMatriculaAdmin(admin.ModelAdmin):
    list_display = ['estudiante', 'periodo', 'fecha_hora_inicio', 'fecha_hora_fin', 'prioridad']
    list_filter = ['periodo']
    search_fields = ['estudiante__username', 'estudiante__first_name', 'estudiante__last_name']
    ordering = ['fecha_hora_inicio']


@admin.register(TipoBeca)
class TipoBecaAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'porcentaje_default', 'orden']


@admin.register(Beca)
class BecaAdmin(admin.ModelAdmin):
    list_display = ['estudiante', 'tipo', 'periodo', 'porcentaje_cobertura', 'activa', 'aprobada_por']
    list_filter = ['tipo', 'periodo', 'activa']
    search_fields = ['estudiante__username', 'estudiante__first_name', 'estudiante__last_name']


@admin.register(MetodoPago)
class MetodoPagoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'orden']


@admin.register(EstadoPago)
class EstadoPagoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'orden']


@admin.register(Pago)
class PagoAdmin(admin.ModelAdmin):
    list_display = ['estudiante', 'periodo', 'monto_base', 'porcentaje_recargo',
                     'monto_recargo', 'monto_beca', 'monto_total', 'metodo', 'estado', 'fecha_pago']
    list_filter = ['estado', 'metodo', 'periodo']
    search_fields = ['estudiante__username', 'referencia']
