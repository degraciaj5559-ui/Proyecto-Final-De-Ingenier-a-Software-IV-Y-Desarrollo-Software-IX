from .models import Notificacion


def notificaciones_globales(request):
    """Pone el contador de no leídas disponible en TODAS las plantillas
    (antes solo estaba disponible en dashboard/portal). Las vistas que ya
    lo pasan explícitamente en su contexto simplemente lo sobrescriben
    con el mismo valor."""
    if not request.user.is_authenticated:
        return {}
    return {
        'notificaciones_no_leidas': Notificacion.objects.filter(usuario=request.user, leida=False).count(),
    }
