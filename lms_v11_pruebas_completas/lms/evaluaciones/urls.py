from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_evaluaciones, name='lista_evaluaciones'),
    path('crear/', views.crear_evaluacion, name='crear_evaluacion'),
    path('<int:pk>/editar/', views.editar_evaluacion, name='editar_evaluacion'),
    path('<int:evaluacion_pk>/calificaciones/', views.registrar_calificaciones, name='registrar_calificaciones'),
    path('mis-calificaciones/', views.mis_calificaciones, name='mis_calificaciones'),
    path('historial/curso/<int:curso_pk>/', views.historial_calificaciones_docente, name='historial_docente'),
]
