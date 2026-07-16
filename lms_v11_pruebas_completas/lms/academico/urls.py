from django.urls import path
from . import views

urlpatterns = [
    # Panel de configuración (paso a paso)
    path('configuracion/', views.configuracion_academica, name='configuracion_academica'),
    # Horario
    path('horario/', views.mi_horario, name='mi_horario'),
    path('horario/curso/<int:curso_pk>/', views.gestionar_horario_curso, name='gestionar_horario_curso'),
    path('horario/eliminar/<int:pk>/', views.eliminar_horario, name='eliminar_horario'),
    # Años
    path('anios/', views.lista_anios, name='lista_anios'),
    path('anios/nuevo/', views.crear_anio, name='crear_anio'),
    path('anios/<int:pk>/editar/', views.editar_anio, name='editar_anio'),
    path('anios/<int:pk>/eliminar/', views.eliminar_anio, name='eliminar_anio'),
    # Carreras
    path('carreras/', views.lista_carreras, name='lista_carreras'),
    path('carreras/nueva/', views.crear_carrera, name='crear_carrera'),
    path('carreras/<int:pk>/editar/', views.editar_carrera, name='editar_carrera'),
    # Grupos
    path('grupos/', views.lista_grupos, name='lista_grupos'),
    path('grupos/nuevo/', views.crear_grupo, name='crear_grupo'),
    path('grupos/<int:pk>/editar/', views.editar_grupo, name='editar_grupo'),
    path('grupos/<int:pk>/', views.detalle_grupo, name='detalle_grupo'),
    # Asignaturas
    path('asignaturas/', views.lista_asignaturas, name='lista_asignaturas'),
    path('asignaturas/nueva/', views.crear_asignatura, name='crear_asignatura'),
    path('asignaturas/<int:pk>/editar/', views.editar_asignatura, name='editar_asignatura'),
]
