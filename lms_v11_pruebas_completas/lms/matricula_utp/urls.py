from django.urls import path
from . import views

urlpatterns = [
    path('cita/', views.mi_cita_matricula, name='mi_cita_matricula'),
    path('cita/generar/', views.generar_citas, name='generar_citas'),
    path('horario/', views.armar_horario, name='armar_horario'),
    path('horario/agregar/<int:curso_pk>/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('horario/quitar/<int:matricula_pk>/', views.quitar_del_carrito, name='quitar_del_carrito'),
    path('confirmar/', views.confirmar_matricula, name='confirmar_matricula'),
    path('pagos/', views.mis_pagos, name='mis_pagos'),
    path('becas/', views.lista_becas, name='lista_becas'),
    path('becas/nueva/', views.crear_beca, name='crear_beca'),
    path('estudiantes/', views.listado_estudiantes, name='listado_estudiantes'),
]
