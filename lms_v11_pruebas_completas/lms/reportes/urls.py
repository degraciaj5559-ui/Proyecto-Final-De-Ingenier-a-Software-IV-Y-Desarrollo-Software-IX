from django.urls import path
from . import views

urlpatterns = [
    path('rendimiento/', views.reporte_rendimiento, name='reporte_rendimiento'),
    path('historial/', views.historial_estudiante, name='historial_propio'),
    path('historial/<int:estudiante_pk>/', views.historial_estudiante, name='historial_estudiante'),
]
