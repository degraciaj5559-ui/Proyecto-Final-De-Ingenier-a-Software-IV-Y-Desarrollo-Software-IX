from django.urls import path
from . import views

urlpatterns = [
    path('registro/', views.registro, name='registro'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('perfil/', views.perfil, name='perfil'),
    path('lista/', views.lista_usuarios, name='lista_usuarios'),
    path('nuevo/', views.crear_usuario_admin, name='crear_usuario_admin'),
    path('docente/<int:pk>/', views.detalle_docente, name='detalle_docente'),
    path('docente/<int:docente_pk>/asignar/', views.asignar_docente, name='asignar_docente'),
    path('docente/<int:docente_pk>/quitar/<int:curso_pk>/', views.quitar_curso_docente, name='quitar_curso_docente'),
]
