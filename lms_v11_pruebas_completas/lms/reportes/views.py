from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Count, Max, Min
from cursos.models import Curso, Matricula
from evaluaciones.models import Calificacion, Evaluacion
from usuarios.models import Usuario


@login_required
def reporte_rendimiento(request):
    user = request.user

    if user.is_estudiante():
        calificaciones = Calificacion.objects.filter(
            estudiante=user
        ).select_related('evaluacion__curso')

        cursos_data = {}
        for cal in calificaciones:
            curso = cal.evaluacion.curso
            if curso.pk not in cursos_data:
                cursos_data[curso.pk] = {
                    'curso': curso, 'notas': [], 'evaluaciones': []
                }
            cursos_data[curso.pk]['notas'].append(float(cal.nota))
            cursos_data[curso.pk]['evaluaciones'].append(cal)

        for data in cursos_data.values():
            notas = data['notas']
            data['promedio'] = round(sum(notas) / len(notas), 2) if notas else 0
            data['nota_max'] = max(notas) if notas else 0
            data['nota_min'] = min(notas) if notas else 0
            data['aprobado'] = data['promedio'] >= 60

        promedio_general = calificaciones.aggregate(p=Avg('nota'))['p']
        return render(request, 'reportes/reporte_estudiante.html', {
            'cursos_data': list(cursos_data.values()),
            'promedio_general': round(promedio_general, 2) if promedio_general else 0,
        })

    elif user.is_docente():
        cursos = Curso.objects.filter(docente=user, activo=True)
        cursos_data = []
        for curso in cursos:
            cals = Calificacion.objects.filter(evaluacion__curso=curso)
            data = cals.aggregate(
                promedio=Avg('nota'), max_nota=Max('nota'), min_nota=Min('nota'),
                total=Count('id')
            )
            aprobados = cals.filter(nota__gte=60).count()
            cursos_data.append({
                'curso': curso,
                'total_estudiantes': curso.estudiantes_inscritos(),
                'promedio': round(data['promedio'], 2) if data['promedio'] else 0,
                'max_nota': data['max_nota'] or 0,
                'min_nota': data['min_nota'] or 0,
                'total_calificaciones': data['total'] or 0,
                'aprobados': aprobados,
            })
        return render(request, 'reportes/reporte_docente.html', {'cursos_data': cursos_data})

    else:  # Administrador
        stats = {
            'total_usuarios': Usuario.objects.count(),
            'total_estudiantes': Usuario.objects.filter(rol='estudiante').count(),
            'total_docentes': Usuario.objects.filter(rol='docente').count(),
            'total_cursos': Curso.objects.count(),
            'cursos_activos': Curso.objects.filter(activo=True).count(),
            'total_matriculas': Matricula.objects.filter(activa=True).count(),
            'total_evaluaciones': Evaluacion.objects.count(),
            'total_calificaciones': Calificacion.objects.count(),
        }
        promedio_global = Calificacion.objects.aggregate(p=Avg('nota'))['p']
        stats['promedio_global'] = round(promedio_global, 2) if promedio_global else 0

        cursos_top = []
        for curso in Curso.objects.filter(activo=True):
            data = Calificacion.objects.filter(
                evaluacion__curso=curso
            ).aggregate(promedio=Avg('nota'))
            cursos_top.append({
                'curso': curso,
                'promedio': round(data['promedio'], 2) if data['promedio'] else 0,
                'estudiantes': curso.estudiantes_inscritos(),
            })
        cursos_top.sort(key=lambda x: x['promedio'], reverse=True)

        return render(request, 'reportes/reporte_admin.html', {
            'stats': stats,
            'cursos_top': cursos_top[:10],
        })


@login_required
def historial_estudiante(request, estudiante_pk=None):
    if estudiante_pk and (request.user.is_docente() or request.user.is_administrador()):
        estudiante = get_object_or_404(Usuario, pk=estudiante_pk, rol='estudiante')
    elif request.user.is_estudiante():
        estudiante = request.user
    else:
        messages.error(request, 'Acceso no autorizado.')
        return render(request, 'reportes/historial.html', {})

    matriculas = Matricula.objects.filter(
        estudiante=estudiante
    ).select_related('curso__docente', 'curso__periodo')

    historial = []
    for matricula in matriculas:
        cals = Calificacion.objects.filter(
            estudiante=estudiante, evaluacion__curso=matricula.curso
        ).select_related('evaluacion')
        promedio = cals.aggregate(p=Avg('nota'))['p']
        historial.append({
            'matricula': matricula,
            'calificaciones': cals,
            'promedio': round(promedio, 2) if promedio else 0,
            'aprobado': (promedio or 0) >= 60,
        })

    return render(request, 'reportes/historial.html', {
        'estudiante': estudiante,
        'historial': historial,
    })
