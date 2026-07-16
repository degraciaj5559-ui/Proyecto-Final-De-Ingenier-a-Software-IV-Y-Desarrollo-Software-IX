from django.urls import path
from . import views

urlpatterns = [
    # Contenido del curso
    path('curso/<int:curso_pk>/', views.aula_curso, name='aula_curso'),
    path('curso/<int:curso_pk>/tema/nuevo/', views.crear_tema, name='crear_tema'),
    path('tema/<int:tema_pk>/recurso/nuevo/', views.crear_recurso, name='crear_recurso'),
    path('recurso/<int:pk>/', views.ver_recurso, name='ver_recurso'),
    path('recurso/<int:pk>/progreso/', views.registrar_progreso_paquete, name='registrar_progreso_paquete'),

    # Tareas
    path('curso/<int:curso_pk>/tarea/nueva/', views.crear_tarea, name='crear_tarea'),
    path('tarea/<int:pk>/', views.detalle_tarea, name='detalle_tarea'),
    path('entrega/<int:entrega_pk>/calificar/', views.calificar_entrega, name='calificar_entrega'),
    path('entrega/<int:entrega_pk>/calificar-rubrica/', views.calificar_con_rubrica, name='calificar_con_rubrica'),
    path('tarea/<int:tarea_pk>/similitud/verificar/', views.verificar_similitud, name='verificar_similitud'),
    path('tarea/<int:tarea_pk>/similitud/', views.resultado_similitud, name='resultado_similitud'),

    # Foros
    path('curso/<int:curso_pk>/foro/nuevo/', views.crear_foro, name='crear_foro'),
    path('foro/<int:pk>/', views.detalle_foro, name='detalle_foro'),
    path('foro/<int:foro_pk>/discusion/nueva/', views.crear_discusion, name='crear_discusion'),
    path('discusion/<int:pk>/', views.detalle_discusion, name='detalle_discusion'),

    # Cuestionarios
    path('curso/<int:curso_pk>/cuestionario/nuevo/', views.crear_cuestionario, name='crear_cuestionario'),
    path('cuestionario/<int:pk>/', views.detalle_cuestionario, name='detalle_cuestionario'),
    path('cuestionario/<int:pk>/preguntas/', views.gestionar_preguntas, name='gestionar_preguntas'),
    path('cuestionario/<int:pk>/publicar/', views.publicar_cuestionario, name='publicar_cuestionario'),
    path('pregunta/<int:pregunta_pk>/opciones/', views.editar_opciones, name='editar_opciones'),
    path('cuestionario/<int:pk>/iniciar/', views.iniciar_intento, name='iniciar_intento'),
    path('intento/<int:pk>/resolver/', views.resolver_intento, name='resolver_intento'),
    path('intento/<int:pk>/resultado/', views.resultado_intento, name='resultado_intento'),

    # Calendario
    path('calendario/', views.calendario, name='calendario'),
    path('calendario/nuevo/', views.crear_evento, name='crear_evento'),
    path('calendario.ics', views.calendario_ics, name='calendario_ics'),

    # Mensajería
    path('mensajes/', views.bandeja_mensajes, name='bandeja_mensajes'),
    path('mensajes/nuevo/', views.nueva_conversacion, name='nueva_conversacion'),
    path('mensajes/<int:pk>/', views.ver_conversacion, name='ver_conversacion'),

    # Asistencia
    path('curso/<int:curso_pk>/asistencia/', views.lista_asistencia, name='lista_asistencia'),
    path('curso/<int:curso_pk>/asistencia/nueva/', views.crear_sesion_asistencia, name='crear_sesion_asistencia'),
    path('asistencia/<int:pk>/tomar/', views.tomar_asistencia, name='tomar_asistencia'),
    path('curso/<int:curso_pk>/mi-asistencia/', views.mi_asistencia, name='mi_asistencia'),

    # Glosario
    path('curso/<int:curso_pk>/glosario/', views.lista_glosario, name='lista_glosario'),
    path('curso/<int:curso_pk>/glosario/nuevo/', views.crear_termino_glosario, name='crear_termino_glosario'),

    # Rúbricas
    path('curso/<int:curso_pk>/rubricas/', views.lista_rubricas, name='lista_rubricas'),
    path('curso/<int:curso_pk>/rubricas/nueva/', views.crear_rubrica, name='crear_rubrica'),
    path('rubrica/<int:pk>/criterios/', views.editar_criterios_rubrica, name='editar_criterios_rubrica'),

    # Talleres (evaluación por pares)
    path('curso/<int:curso_pk>/taller/nuevo/', views.crear_taller, name='crear_taller'),
    path('taller/<int:pk>/', views.detalle_taller, name='detalle_taller'),
    path('taller/<int:pk>/asignar-revisiones/', views.asignar_revisiones, name='asignar_revisiones'),
    path('revision/<int:asignacion_pk>/', views.revisar_par, name='revisar_par'),

    # Grupos del curso
    path('curso/<int:curso_pk>/grupos/', views.lista_grupos_curso, name='lista_grupos_curso'),
    path('curso/<int:curso_pk>/grupos/nuevo/', views.crear_grupo_curso, name='crear_grupo_curso'),
    path('grupo/<int:grupo_pk>/miembros/', views.actualizar_miembros_grupo, name='actualizar_miembros_grupo'),

    # Restricciones de acceso
    path('requisito/<str:modelo>/<int:pk>/nuevo/', views.agregar_requisito, name='agregar_requisito'),

    # Videoconferencia
    path('curso/<int:curso_pk>/sesion-virtual/nueva/', views.crear_sesion_virtual, name='crear_sesion_virtual'),

    # Duplicar curso (copia de seguridad simplificada)
    path('curso/<int:curso_pk>/duplicar/', views.duplicar_curso, name='duplicar_curso'),
]
