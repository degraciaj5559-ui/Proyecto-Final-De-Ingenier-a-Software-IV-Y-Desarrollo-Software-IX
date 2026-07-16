from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Count
from .models import Evaluacion, Calificacion
from .forms import EvaluacionForm, CalificacionForm, CalificacionBulkForm
from cursos.models import Curso, Matricula
from notificaciones.models import Notificacion


@login_required
def lista_evaluaciones(request):
    user = request.user
    if user.is_docente():
        evaluaciones = Evaluacion.objects.filter(
            curso__docente=user
        ).select_related('curso__grupo','curso__asignatura').order_by('-fecha_creacion')
    elif user.is_estudiante():
        cursos_ids = Matricula.objects.filter(
            estudiante=user, activa=True
        ).values_list('curso_id', flat=True)
        evaluaciones = Evaluacion.objects.filter(
            curso_id__in=cursos_ids
        ).select_related('curso').order_by('-fecha_creacion')
    else:
        evaluaciones = Evaluacion.objects.all().select_related('curso').order_by('-fecha_creacion')

    curso_id = request.GET.get('curso')
    if curso_id:
        evaluaciones = evaluaciones.filter(curso_id=curso_id)

    return render(request, 'evaluaciones/lista_evaluaciones.html', {'evaluaciones': evaluaciones})


@login_required
def crear_evaluacion(request):
    if not (request.user.is_docente() or request.user.is_administrador()):
        messages.error(request, 'Sin permiso para crear evaluaciones.')
        return redirect('lista_evaluaciones')
    if request.method == 'POST':
        form = EvaluacionForm(request.POST, user=request.user)
        if form.is_valid():
            evaluacion = form.save()
            # Notificar estudiantes
            for m in Matricula.objects.filter(curso=evaluacion.curso, activa=True):
                Notificacion.objects.create(
                    usuario=m.estudiante,
                    titulo='Nueva evaluación publicada',
                    mensaje=f'{evaluacion.curso.nombre}: nueva evaluación "{evaluacion.titulo}" — {evaluacion.porcentaje}%',
                    tipo_id='info'
                )
            messages.success(request, f'Evaluación "{evaluacion.titulo}" creada.')
            return redirect('lista_evaluaciones')
    else:
        form = EvaluacionForm(user=request.user)
    return render(request, 'evaluaciones/form_evaluacion.html', {'form': form, 'titulo': 'Crear Evaluación'})


@login_required
def editar_evaluacion(request, pk):
    evaluacion = get_object_or_404(Evaluacion, pk=pk)
    if not (request.user.is_docente() or request.user.is_administrador()):
        messages.error(request, 'Sin permiso.')
        return redirect('lista_evaluaciones')
    if request.method == 'POST':
        form = EvaluacionForm(request.POST, instance=evaluacion, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Evaluación actualizada.')
            return redirect('lista_evaluaciones')
    else:
        form = EvaluacionForm(instance=evaluacion, user=request.user)
    return render(request, 'evaluaciones/form_evaluacion.html', {'form': form, 'titulo': 'Editar Evaluación'})


@login_required
def registrar_calificaciones(request, evaluacion_pk):
    evaluacion = get_object_or_404(Evaluacion, pk=evaluacion_pk)
    if not (request.user.is_docente() or request.user.is_administrador()):
        messages.error(request, 'Sin permiso.')
        return redirect('lista_evaluaciones')
    if request.method == 'POST':
        form = CalificacionBulkForm(request.POST, evaluacion=evaluacion)
        if form.is_valid():
            for m in Matricula.objects.filter(curso=evaluacion.curso, activa=True):
                key  = f'nota_{m.estudiante.pk}'
                nota = form.cleaned_data.get(key)
                if nota is not None:
                    cal, created = Calificacion.objects.update_or_create(
                        evaluacion=evaluacion, estudiante=m.estudiante,
                        defaults={'nota': nota}
                    )
                    if created:
                        Notificacion.objects.create(
                            usuario=m.estudiante,
                            titulo='Nueva calificación registrada',
                            mensaje=f'{evaluacion.titulo}: tu nota es {nota}/100',
                            tipo_id='success'
                        )
            messages.success(request, 'Calificaciones guardadas.')
            return redirect('lista_evaluaciones')
    else:
        form = CalificacionBulkForm(evaluacion=evaluacion)
    return render(request, 'evaluaciones/registrar_calificaciones.html', {
        'form': form, 'evaluacion': evaluacion
    })


@login_required
def mis_calificaciones(request):
    if not request.user.is_estudiante():
        return redirect('lista_evaluaciones')
    calificaciones = Calificacion.objects.filter(
        estudiante=request.user
    ).select_related('evaluacion__curso__asignatura__carrera').order_by('evaluacion__curso__nombre')

    cursos_data = {}
    for cal in calificaciones:
        curso = cal.evaluacion.curso
        if curso.pk not in cursos_data:
            cursos_data[curso.pk] = {'curso': curso, 'calificaciones': []}
        cursos_data[curso.pk]['calificaciones'].append(cal)
    for data in cursos_data.values():
        notas = [float(c.nota) for c in data['calificaciones']]
        data['promedio'] = round(sum(notas)/len(notas), 2) if notas else 0

    promedio_general = calificaciones.aggregate(p=Avg('nota'))['p']
    return render(request, 'evaluaciones/mis_calificaciones.html', {
        'cursos_data': list(cursos_data.values()),
        'promedio_general': round(promedio_general, 2) if promedio_general else 0,
    })


@login_required
def historial_calificaciones_docente(request, curso_pk):
    """Docente ve el historial completo de calificaciones de su curso."""
    curso = get_object_or_404(Curso, pk=curso_pk)
    if not (request.user.is_docente() or request.user.is_administrador()):
        messages.error(request, 'Sin permiso.')
        return redirect('lista_evaluaciones')

    evaluaciones = Evaluacion.objects.filter(curso=curso).order_by('fecha_creacion')
    matriculas   = Matricula.objects.filter(curso=curso, activa=True).select_related('estudiante')

    # Tabla: estudiante x evaluacion
    tabla = []
    for m in matriculas:
        fila = {'estudiante': m.estudiante, 'notas': [], 'promedio': 0}
        notas_valores = []
        for ev in evaluaciones:
            cal = Calificacion.objects.filter(evaluacion=ev, estudiante=m.estudiante).first()
            fila['notas'].append(cal)
            if cal:
                notas_valores.append(float(cal.nota))
        fila['promedio'] = round(sum(notas_valores)/len(notas_valores), 2) if notas_valores else 0
        tabla.append(fila)

    # Promedio por evaluacion
    promedios_ev = []
    for ev in evaluaciones:
        p = Calificacion.objects.filter(evaluacion=ev).aggregate(p=Avg('nota'))['p']
        promedios_ev.append(round(p, 2) if p else 0)

    return render(request, 'evaluaciones/historial_docente.html', {
        'curso': curso,
        'evaluaciones': evaluaciones,
        'tabla': tabla,
        'promedios_ev': promedios_ev,
    })
