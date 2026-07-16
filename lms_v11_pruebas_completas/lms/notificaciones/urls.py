from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_notificaciones, name='lista_notificaciones'),
    path('no-leidas.json', views.no_leidas_json, name='notificaciones_no_leidas_json'),
    path('<int:pk>/leida/', views.marcar_leida, name='marcar_leida'),
    path('<int:pk>/eliminar/', views.eliminar_notificacion, name='eliminar_notificacion'),
]
