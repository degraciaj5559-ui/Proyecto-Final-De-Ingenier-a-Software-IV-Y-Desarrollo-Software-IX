from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Notificacion


@login_required
def lista_notificaciones(request):
    notificaciones = Notificacion.objects.filter(usuario=request.user)
    # Marcar todas como leídas al ver la lista
    notificaciones.filter(leida=False).update(leida=True)
    return render(request, 'notificaciones/lista.html', {'notificaciones': notificaciones})


@login_required
def marcar_leida(request, pk):
    notificacion = get_object_or_404(Notificacion, pk=pk, usuario=request.user)
    notificacion.leida = True
    notificacion.save()
    return redirect('lista_notificaciones')


@login_required
def eliminar_notificacion(request, pk):
    notificacion = get_object_or_404(Notificacion, pk=pk, usuario=request.user)
    notificacion.delete()
    return redirect('lista_notificaciones')


@login_required
def no_leidas_json(request):
    """Endpoint liviano para que el cliente (barra superior / PWA) haga
    polling y muestre notificaciones nativas del navegador sin recargar
    la página — el equivalente funcional a push notifications sin
    depender de un servicio push externo con claves VAPID."""
    qs = Notificacion.objects.filter(usuario=request.user, leida=False).order_by('-fecha_creacion')[:10]
    return JsonResponse({
        'total': qs.count(),
        'items': [
            {'id': n.pk, 'titulo': n.titulo, 'mensaje': n.mensaje, 'fecha': n.fecha_creacion.isoformat()}
            for n in qs
        ],
    })
