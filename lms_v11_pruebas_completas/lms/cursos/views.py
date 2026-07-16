from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Curso, Matricula, PeriodoAcademico
from .forms import CursoForm, MatriculaForm, PeriodoAcademicoForm
from academico.models import Carrera, Anio, Grupo
from notificaciones.models import Notificacion


def _limpiar_filtro(valor):
    """Normaliza un valor de filtro venido de GET/POST.

    Los inputs ocultos del formulario renderizan `None` como el texto
    literal "None" cuando el filtro no está aplicado (comportamiento de
    los templates de Django). Sin esta limpieza, ese string llega como
    "truthy" y termina usándose como id en un .filter(), provocando
    'Field "id" expected a number but got 'None''.
    """
    if valor is None or valor == '' or valor == 'None':
        return None
    return valor


def _get_filtros(request):
    return {
        'anio_id':    _limpiar_filtro(request.GET.get('anio') or request.POST.get('anio')),
        'carrera_id': _limpiar_filtro(request.GET.get('carrera') or request.POST.get('carrera')),
        'turno':      _limpiar_filtro(request.GET.get('turno') or request.POST.get('turno')),
        'grupo_id':   _limpiar_filtro(request.GET.get('grupo') or request.POST.get('grupo')),
    }


@login_required
def lista_cursos(request):
    user = request.user
    if user.is_estudiante():
        cursos = Curso.objects.filter(activo=True).select_related('docente', 'periodo', 'grupo', 'asignatura')
        matriculas_ids = Matricula.objects.filter(
            estudiante=user, activa=True
        ).values_list('curso_id', flat=True)
        context = {'cursos': cursos, 'matriculas_ids': list(matriculas_ids)}
    elif user.is_docente():
        cursos = Curso.objects.filter(docente=user).select_related('periodo', 'grupo', 'asignatura')
        context = {'cursos': cursos}
    else:
        cursos = Curso.objects.all().select_related('docente', 'periodo', 'grupo', 'asignatura')
        context = {'cursos': cursos}
    return render(request, 'cursos/lista_cursos.html', context)


@login_required
def detalle_curso(request, pk):
    curso = get_object_or_404(Curso, pk=pk)
    matriculas = Matricula.objects.filter(curso=curso, activa=True).select_related('estudiante')
    ya_matriculado = False
    if request.user.is_estudiante():
        ya_matriculado = Matricula.objects.filter(
            estudiante=request.user, curso=curso, activa=True
        ).exists()
    return render(request, 'cursos/detalle_curso.html', {
        'curso': curso, 'matriculas': matriculas, 'ya_matriculado': ya_matriculado
    })


@login_required
def crear_curso(request):
    if not request.user.is_administrador():
        messages.error(request, 'No tienes permiso para crear cursos.')
        return redirect('lista_cursos')

    filtros = _get_filtros(request)
    anios    = Anio.objects.all()
    carreras = Carrera.objects.filter(activa=True)
    turnos   = Grupo.TURNO_CHOICES if hasattr(Grupo, 'TURNO_CHOICES') else [
        ('matutino','Matutino'),('vespertino','Vespertino'),('nocturno','Nocturno')
    ]
    grupos = Grupo.objects.filter(activo=True).select_related('carrera','anio')
    if filtros['anio_id']:
        grupos = grupos.filter(anio_id=filtros['anio_id'])
    if filtros['carrera_id']:
        grupos = grupos.filter(carrera_id=filtros['carrera_id'])
    if filtros['turno']:
        grupos = grupos.filter(turno=filtros['turno'])

    if request.method == 'POST':
        form = CursoForm(request.POST, **filtros)
        if form.is_valid():
            form.save()
            messages.success(request, 'Curso creado correctamente.')
            return redirect('lista_cursos')
    else:
        form = CursoForm(**filtros)

    return render(request, 'cursos/form_curso.html', {
        'form': form, 'titulo': 'Crear Curso',
        'anios': anios, 'carreras': carreras, 'turnos': turnos,
        'grupos': grupos, 'filtros': filtros,
    })


@login_required
def editar_curso(request, pk):
    curso = get_object_or_404(Curso, pk=pk)
    if not request.user.is_administrador():
        messages.error(request, 'No tienes permiso para editar cursos.')
        return redirect('lista_cursos')

    filtros = _get_filtros(request)
    anios    = Anio.objects.all()
    carreras = Carrera.objects.filter(activa=True)
    turnos   = [('matutino','Matutino'),('vespertino','Vespertino'),('nocturno','Nocturno')]
    grupos   = Grupo.objects.filter(activo=True).select_related('carrera','anio')

    if request.method == 'POST':
        form = CursoForm(request.POST, instance=curso, **filtros)
        if form.is_valid():
            form.save()
            messages.success(request, 'Curso actualizado correctamente.')
            return redirect('detalle_curso', pk=pk)
    else:
        form = CursoForm(instance=curso, **filtros)

    return render(request, 'cursos/form_curso.html', {
        'form': form, 'titulo': 'Editar Curso',
        'anios': anios, 'carreras': carreras, 'turnos': turnos,
        'grupos': grupos, 'filtros': filtros,
    })


@login_required
def matricular_estudiante(request, curso_pk):
    curso = get_object_or_404(Curso, pk=curso_pk)
    if not request.user.is_estudiante():
        messages.error(request, 'Solo los estudiantes pueden matricularse.')
        return redirect('detalle_curso', pk=curso_pk)
    if curso.cupos_disponibles() <= 0:
        messages.error(request, 'No hay cupos disponibles en este curso.')
        return redirect('detalle_curso', pk=curso_pk)
    matricula, created = Matricula.objects.get_or_create(
        estudiante=request.user, curso=curso, defaults={'activa': True}
    )
    if created:
        Notificacion.objects.create(
            usuario=request.user,
            titulo='Matrícula exitosa',
            mensaje=f'Te has matriculado exitosamente en: {curso.nombre}',
            tipo_id='info'
        )
        messages.success(request, f'Te has matriculado en {curso.nombre}.')
    else:
        messages.info(request, 'Ya estás matriculado en este curso.')
    return redirect('detalle_curso', pk=curso_pk)


@login_required
def cancelar_matricula(request, matricula_pk):
    matricula = get_object_or_404(Matricula, pk=matricula_pk, estudiante=request.user)
    matricula.activa = False
    matricula.save()
    messages.success(request, f'Matrícula en {matricula.curso.nombre} cancelada.')
    return redirect('lista_cursos')


@login_required
def mis_cursos(request):
    if request.user.is_estudiante():
        matriculas = Matricula.objects.filter(
            estudiante=request.user, activa=True
        ).select_related('curso__docente', 'curso__grupo', 'curso__asignatura')
        return render(request, 'cursos/mis_cursos.html', {'matriculas': matriculas})
    return redirect('lista_cursos')