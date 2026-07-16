from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', TemplateView.as_view(template_name='home/index.html'), name='home'),
    path('usuarios/', include('usuarios.urls')),
    path('cursos/', include('cursos.urls')),
    path('evaluaciones/', include('evaluaciones.urls')),
    path('reportes/', include('reportes.urls')),
    path('notificaciones/', include('notificaciones.urls')),
    path('academico/', include('academico.urls')),
    path('facultades/', include('facultades.urls')),
    path('matricula/', include('matricula_utp.urls')),
    path('aula/', include('aula_virtual.urls')),
    path('dashboard/', include('usuarios.urls_dashboard')),
    path('portal/', include('usuarios.urls_portal')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
