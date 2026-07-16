from django.conf import settings


def marca_institucional(request):
    """Inyecta el nombre y el refrán (slogan) del proyecto en todos los templates."""
    return {
        'PROJECT_NAME': getattr(settings, 'PROJECT_NAME', 'LMS Universitario'),
        'PROJECT_SLOGAN': getattr(settings, 'PROJECT_SLOGAN', ''),
    }
