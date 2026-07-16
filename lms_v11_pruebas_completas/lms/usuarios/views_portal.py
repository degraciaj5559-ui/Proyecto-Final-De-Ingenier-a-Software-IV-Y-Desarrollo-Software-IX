"""
Páginas principales ('portal') por rol.

Estas vistas no reemplazan el dashboard administrativo existente
(usuarios/views_dashboard.py) -- lo complementan con una plantilla tipo
"campus virtual" (inspirada en Moodle) con filtros de búsqueda, listado de
cursos, matrícula y gestión rápida. Todas enlazan de vuelta al Dashboard
completo y al Perfil de cada rol.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q

from cursos.models import Curso, Matricula
from usuarios.models import Usuario
from academico.models import Carrera, Anio, Grupo, Turno, Asignatura
from facultades.models import Facultad
from notificaciones.models import Notificacion


@login_required
def portal_home(request):
    """Redirige al portal correspondiente según el rol del usuario."""
    user = request.user
    if user.is_estudiante():
        return redirect('portal_estudiante')
    if user.is_docente():
        return redirect('portal_docente')
    if user.is_administrador():
        return redirect('portal_administrador')
    return redirect('dashboard')


def _filtros_curso(request):
    """Lee los filtros de búsqueda comunes desde el querystring."""
    return {
        'q_profesor':   (request.GET.get('profesor') or '').strip(),
        'q_asignatura': (request.GET.get('asignatura') or '').strip(),
        'turno_id':     request.GET.get('turno') or '',
        'facultad_id':  request.GET.get('facultad') or '',
        'carrera_id':   request.GET.get('carrera') or '',
        'anio_id':      request.GET.get('anio') or '',
    }


def _aplicar_filtros_curso(cursos_qs, filtros):
    f = filtros
    if f['q_profesor']:
        cursos_qs = cursos_qs.filter(
            Q(docente__first_name__icontains=f['q_profesor']) |
            Q(docente__last_name__icontains=f['q_profesor']) |
            Q(docente_nombre_manual__icontains=f['q_profesor'])
        )
    if f['q_asignatura']:
        cursos_qs = cursos_qs.filter(
            Q(nombre__icontains=f['q_asignatura']) |
            Q(asignatura__nombre__icontains=f['q_asignatura']) |
            Q(codigo__icontains=f['q_asignatura'])
        )
    if f['turno_id']:
        cursos_qs = cursos_qs.filter(grupo__turno_id=f['turno_id'])
    if f['facultad_id']:
        cursos_qs = cursos_qs.filter(
            Q(asignatura__carrera__facultad_id=f['facultad_id']) |
            Q(grupo__carrera__facultad_id=f['facultad_id'])
        )
    if f['carrera_id']:
        cursos_qs = cursos_qs.filter(
            Q(asignatura__carrera_id=f['carrera_id']) |
            Q(grupo__carrera_id=f['carrera_id'])
        )
    if f['anio_id']:
        cursos_qs = cursos_qs.filter(
            Q(asignatura__anio_id=f['anio_id']) |
            Q(grupo__anio_id=f['anio_id'])
        )
    return cursos_qs.distinct()


@login_required
def portal_estudiante(request):
    user = request.user
    if not user.is_estudiante():
        messages.error(request, 'Esta página es exclusiva para estudiantes.')
        return redirect('portal_home')

    filtros = _filtros_curso(request)
    cursos_disponibles = Curso.objects.filter(activo=True).select_related(
        'docente', 'asignatura__carrera__facultad', 'grupo__carrera', 'grupo__turno', 'grupo__anio', 'periodo'
    )
    cursos_disponibles = _aplicar_filtros_curso(cursos_disponibles, filtros)

    matriculas = Matricula.objects.filter(estudiante=user, activa=True).select_related(
        'curso__docente', 'curso__asignatura', 'curso__grupo__turno'
    )
    matriculas_ids = list(matriculas.values_list('curso_id', flat=True))

    context = {
        'cursos_disponibles': cursos_disponibles,
        'matriculas': matriculas,
        'matriculas_ids': matriculas_ids,
        'total_cursos': matriculas.count(),
        'filtros': filtros,
        'facultades': Facultad.objects.filter(activa=True),
        'carreras': Carrera.objects.filter(activa=True),
        'turnos': Turno.objects.all(),
        'anios': Anio.objects.all(),
        'notificaciones_no_leidas': Notificacion.objects.filter(usuario=user, leida=False).count(),
    }
    return render(request, 'portal/portal_estudiante.html', context)


@login_required
def portal_docente(request):
    user = request.user
    if not user.is_docente():
        messages.error(request, 'Esta página es exclusiva para docentes.')
        return redirect('portal_home')

    cursos = Curso.objects.filter(docente=user).select_related(
        'asignatura', 'grupo__turno', 'grupo__anio', 'grupo__carrera', 'periodo'
    )

    # Filtro de estudiantes (para localizar y matricular en mis cursos)
    q_nombre = (request.GET.get('nombre') or '').strip()
    anio_id = request.GET.get('anio') or ''
    turno_id = request.GET.get('turno') or ''
    facultad_id = request.GET.get('facultad') or ''
    carrera_id = request.GET.get('carrera') or ''

    estudiantes = Usuario.objects.filter(rol='estudiante')
    if q_nombre:
        estudiantes = estudiantes.filter(
            Q(first_name__icontains=q_nombre) | Q(last_name__icontains=q_nombre) | Q(username__icontains=q_nombre)
        )
    if anio_id:
        estudiantes = estudiantes.filter(matriculas__curso__grupo__anio_id=anio_id)
    if turno_id:
        estudiantes = estudiantes.filter(matriculas__curso__grupo__turno_id=turno_id)
    if facultad_id:
        estudiantes = estudiantes.filter(matriculas__curso__asignatura__carrera__facultad_id=facultad_id)
    if carrera_id:
        estudiantes = estudiantes.filter(
            Q(matriculas__curso__asignatura__carrera_id=carrera_id) |
            Q(matriculas__curso__grupo__carrera_id=carrera_id)
        )
    estudiantes = estudiantes.distinct().order_by('last_name', 'first_name')
    hay_filtro_estudiante = any([q_nombre, anio_id, turno_id, facultad_id, carrera_id])

    context = {
        'cursos': cursos,
        'total_cursos': cursos.count(),
        'estudiantes': estudiantes if hay_filtro_estudiante else Usuario.objects.none(),
        'hay_filtro_estudiante': hay_filtro_estudiante,
        'filtro_estudiante': {
            'nombre': q_nombre, 'anio': anio_id, 'turno': turno_id,
            'facultad': facultad_id, 'carrera': carrera_id,
        },
        'facultades': Facultad.objects.filter(activa=True),
        'carreras': Carrera.objects.filter(activa=True),
        'turnos': Turno.objects.all(),
        'anios': Anio.objects.all(),
        'notificaciones_no_leidas': Notificacion.objects.filter(usuario=user, leida=False).count(),
    }
    return render(request, 'portal/portal_docente.html', context)


@login_required
def portal_docente_matricular(request, curso_pk, estudiante_pk):
    """El docente matricula a un estudiante localizado por el filtro en uno de sus cursos."""
    user = request.user
    if not user.is_docente():
        messages.error(request, 'Sin permiso.')
        return redirect('portal_home')
    curso = get_object_or_404(Curso, pk=curso_pk, docente=user)
    estudiante = get_object_or_404(Usuario, pk=estudiante_pk, rol='estudiante')
    if curso.cupos_disponibles() <= 0:
        messages.error(request, 'No hay cupos disponibles en ese curso.')
        return redirect('portal_docente')
    matricula, created = Matricula.objects.get_or_create(
        estudiante=estudiante, curso=curso, defaults={'activa': True}
    )
    if created:
        Notificacion.objects.create(
            usuario=estudiante,
            titulo='Matrícula registrada',
            mensaje=f'{user.get_full_name()} te matriculó en: {curso.nombre}',
            tipo_id='info'
        )
        messages.success(request, f'{estudiante.get_full_name()} fue matriculado en {curso.nombre}.')
    else:
        messages.info(request, f'{estudiante.get_full_name()} ya estaba matriculado en ese curso.')
    return redirect('portal_docente')


@login_required
def portal_administrador(request):
    user = request.user
    if not user.is_administrador():
        messages.error(request, 'Esta página es exclusiva para administradores.')
        return redirect('portal_home')

    # Filtro completo de búsqueda de docentes
    q_nombre = (request.GET.get('nombre') or '').strip()
    anio_id = request.GET.get('anio') or ''
    turno_id = request.GET.get('turno') or ''
    facultad_id = request.GET.get('facultad') or ''
    carrera_id = request.GET.get('carrera') or ''
    materia_id = request.GET.get('asignatura') or ''

    docentes = Usuario.objects.filter(rol='docente').prefetch_related(
        'cursos_docente__asignatura__carrera__facultad',
        'cursos_docente__grupo__turno', 'cursos_docente__grupo__anio', 'cursos_docente__grupo__carrera',
    )
    if q_nombre:
        docentes = docentes.filter(
            Q(first_name__icontains=q_nombre) | Q(last_name__icontains=q_nombre) | Q(username__icontains=q_nombre)
        )
    if anio_id:
        docentes = docentes.filter(
            Q(cursos_docente__asignatura__anio_id=anio_id) | Q(cursos_docente__grupo__anio_id=anio_id)
        )
    if turno_id:
        docentes = docentes.filter(cursos_docente__grupo__turno_id=turno_id)
    if facultad_id:
        docentes = docentes.filter(
            Q(cursos_docente__asignatura__carrera__facultad_id=facultad_id) |
            Q(cursos_docente__grupo__carrera__facultad_id=facultad_id)
        )
    if carrera_id:
        docentes = docentes.filter(
            Q(cursos_docente__asignatura__carrera_id=carrera_id) |
            Q(cursos_docente__grupo__carrera_id=carrera_id)
        )
    if materia_id:
        docentes = docentes.filter(cursos_docente__asignatura_id=materia_id)
    docentes = docentes.distinct().order_by('last_name', 'first_name')

    context = {
        'total_estudiantes': Usuario.objects.filter(rol='estudiante').count(),
        'total_docentes': Usuario.objects.filter(rol='docente').count(),
        'total_cursos': Curso.objects.filter(activo=True).count(),
        'total_facultades': Facultad.objects.filter(activa=True).count(),
        'total_carreras': Carrera.objects.filter(activa=True).count(),
        'cursos': Curso.objects.select_related(
            'docente', 'asignatura', 'grupo__turno'
        ).order_by('-fecha_creacion')[:12],
        'facultades': Facultad.objects.filter(activa=True),
        'carreras': Carrera.objects.filter(activa=True).select_related('facultad'),
        'docentes': docentes,
        'filtro_docente': {
            'nombre': q_nombre, 'anio': anio_id, 'turno': turno_id,
            'facultad': facultad_id, 'carrera': carrera_id, 'asignatura': materia_id,
        },
        'turnos': Turno.objects.all(),
        'anios': Anio.objects.all(),
        'asignaturas': Asignatura.objects.select_related('carrera').all(),
        'notificaciones_no_leidas': Notificacion.objects.filter(usuario=user, leida=False).count(),
    }
    return render(request, 'portal/portal_administrador.html', context)
