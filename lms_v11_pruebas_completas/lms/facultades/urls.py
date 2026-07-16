from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_facultades, name='lista_facultades'),
    path('nueva/', views.crear_facultad, name='crear_facultad'),
    path('<int:pk>/', views.detalle_facultad, name='detalle_facultad'),
    path('<int:pk>/editar/', views.editar_facultad, name='editar_facultad'),
]
