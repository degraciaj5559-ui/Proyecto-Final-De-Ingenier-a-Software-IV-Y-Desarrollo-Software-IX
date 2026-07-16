from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from cursos.models import Curso, Matricula
from evaluaciones.models import Calificacion, Evaluacion
from notificaciones.models import Notificacion
from usuarios.models import Usuario


@login_required
def dashboard(request):
    user = request.user
    context = {'user': user}

    notificaciones_no_leidas = Notificacion.objects.filter(
        usuario=user, leida=False
    ).count()
    context['notificaciones_no_leidas'] = notificaciones_no_leidas

    if user.is_estudiante():
        from django.db.models import Avg
        matriculas = Matricula.objects.filter(
            estudiante=user, activa=True
        ).select_related('curso__docente','curso__grupo','curso__asignatura__carrera__facultad','curso__periodo')
        calificaciones = Calificacion.objects.filter(estudiante=user).select_related('evaluacion__curso')
        promedio_general = calificaciones.aggregate(p=Avg('nota'))['p']
        context.update({
            'matriculas': matriculas,
            'total_cursos': matriculas.count(),
            'calificaciones_recientes': calificaciones.order_by('-fecha_registro')[:5],
            'promedio_general': round(promedio_general, 2) if promedio_general else 0,
        })

    elif user.is_docente():
        from django.db.models import Avg, Count
        cursos = Curso.objects.filter(
            docente=user, activo=True
        ).select_related('grupo','asignatura','periodo')
        total_estudiantes = Matricula.objects.filter(
            curso__in=cursos, activa=True
        ).values('estudiante').distinct().count()
        total_evaluaciones = Evaluacion.objects.filter(curso__in=cursos).count()
        total_calificaciones = Calificacion.objects.filter(evaluacion__curso__in=cursos).count()

        # Stats por curso para el docente
        cursos_data = []
        for curso in cursos:
            evs = Evaluacion.objects.filter(curso=curso).count()
            estudiantes = curso.estudiantes_inscritos()
            avg = Calificacion.objects.filter(
                evaluacion__curso=curso
            ).aggregate(p=Avg('nota'))['p']
            cursos_data.append({
                'curso': curso,
                'evaluaciones': evs,
                'estudiantes': estudiantes,
                'promedio': round(avg, 1) if avg else 0,
            })

        context.update({
            'cursos': cursos,
            'cursos_data': cursos_data,
            'total_cursos': cursos.count(),
            'total_estudiantes': total_estudiantes,
            'total_evaluaciones': total_evaluaciones,
            'total_calificaciones': total_calificaciones,
        })

    elif user.is_administrador():
        from facultades.models import Facultad
        from academico.models import Carrera
        context.update({
            'total_estudiantes': Usuario.objects.filter(rol='estudiante').count(),
            'total_docentes': Usuario.objects.filter(rol='docente').count(),
            'total_cursos': Curso.objects.filter(activo=True).count(),
            'total_matriculas': Matricula.objects.filter(activa=True).count(),
            'total_facultades': Facultad.objects.filter(activa=True).count(),
            'total_carreras': Carrera.objects.filter(activa=True).count(),
            'cursos_recientes': Curso.objects.select_related(
                'docente','grupo'
            ).order_by('-fecha_creacion')[:6],
        })

    return render(request, 'base/dashboard.html', context)
