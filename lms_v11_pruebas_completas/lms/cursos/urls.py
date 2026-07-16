from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_cursos, name='lista_cursos'),
    path('mis-cursos/', views.mis_cursos, name='mis_cursos'),
    path('<int:pk>/', views.detalle_curso, name='detalle_curso'),
    path('crear/', views.crear_curso, name='crear_curso'),
    path('<int:pk>/editar/', views.editar_curso, name='editar_curso'),
    path('<int:curso_pk>/matricular/', views.matricular_estudiante, name='matricular'),
    path('matricula/<int:matricula_pk>/cancelar/', views.cancelar_matricula, name='cancelar_matricula'),
]
