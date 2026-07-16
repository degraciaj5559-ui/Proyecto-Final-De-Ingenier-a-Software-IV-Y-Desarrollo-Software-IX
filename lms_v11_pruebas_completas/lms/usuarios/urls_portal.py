from django.urls import path
from . import views_portal

urlpatterns = [
    path('', views_portal.portal_home, name='portal_home'),
    path('estudiante/', views_portal.portal_estudiante, name='portal_estudiante'),
    path('docente/', views_portal.portal_docente, name='portal_docente'),
    path('docente/matricular/<int:curso_pk>/<int:estudiante_pk>/',
         views_portal.portal_docente_matricular, name='portal_docente_matricular'),
    path('administrador/', views_portal.portal_administrador, name='portal_administrador'),
]
