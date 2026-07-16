from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Facultad
from .forms import FacultadForm
from academico.models import Carrera, Asignatura, Anio, Grupo
from cursos.models import Curso, PeriodoAcademico


@login_required
def lista_facultades(request):
    facultades = Facultad.objects.prefetch_related(
        'carreras__asignaturas',
        'carreras__grupos',
    ).filter(activa=True)
    return render(request, 'facultades/lista_facultades.html', {'facultades': facultades})


@login_required
def detalle_facultad(request, pk):
    facultad = get_object_or_404(Facultad, pk=pk)
    carreras = Carrera.objects.filter(facultad=facultad, activa=True)

    # Filtros
    carrera_id = request.GET.get('carrera')
    anio_id    = request.GET.get('anio')
    periodo_id = request.GET.get('periodo')
    turno      = request.GET.get('turno')
    grupo_id   = request.GET.get('grupo')

    anios    = Anio.objects.all()
    periodos = PeriodoAcademico.objects.all().order_by('-fecha_inicio')
    grupos   = Grupo.objects.filter(activo=True, carrera__facultad=facultad).select_related('carrera','anio')
    turnos   = [('matutino','Matutino'),('vespertino','Vespertino'),('nocturno','Nocturno')]

    # Plan de estudios: asignaturas con cursos (horarios, docente)
    asignaturas_qs = Asignatura.objects.filter(
        carrera__facultad=facultad
    ).select_related('carrera', 'anio').prefetch_related(
        'cursos__horarios',
        'cursos__docente',
        'cursos__grupo',
        'cursos__periodo',
    )
    if carrera_id:
        asignaturas_qs = asignaturas_qs.filter(carrera_id=carrera_id)
    if anio_id:
        asignaturas_qs = asignaturas_qs.filter(anio_id=anio_id)
    if periodo_id:
        asignaturas_qs = asignaturas_qs.filter(cursos__periodo_id=periodo_id).distinct()
    if turno:
        asignaturas_qs = asignaturas_qs.filter(cursos__grupo__turno=turno).distinct()
    if grupo_id:
        asignaturas_qs = asignaturas_qs.filter(cursos__grupo_id=grupo_id).distinct()

    # Agrupar por año
    plan = {}
    for asig in asignaturas_qs:
        key = asig.anio_id
        if key not in plan:
            plan[key] = {'anio': asig.anio, 'asignaturas': []}
        plan[key]['asignaturas'].append(asig)
    plan_ordenado = sorted(plan.values(), key=lambda x: x['anio'].numero)

    return render(request, 'facultades/detalle_facultad.html', {
        'facultad': facultad,
        'carreras': carreras,
        'plan_ordenado': plan_ordenado,
        'anios': anios, 'periodos': periodos,
        'grupos': grupos, 'turnos': turnos,
        'carrera_sel': carrera_id, 'anio_sel': anio_id,
        'periodo_sel': periodo_id, 'turno_sel': turno, 'grupo_sel': grupo_id,
        'filtros_activos': any([carrera_id, anio_id, periodo_id, turno, grupo_id]),
    })


@login_required
def crear_facultad(request):
    if not request.user.is_administrador():
        messages.error(request, 'Solo el administrador puede crear facultades.')
        return redirect('lista_facultades')
    if request.method == 'POST':
        form = FacultadForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Facultad creada correctamente.')
            return redirect('lista_facultades')
    else:
        form = FacultadForm()
    return render(request, 'facultades/form_facultad.html', {'form': form, 'titulo': 'Nueva Facultad'})


@login_required
def editar_facultad(request, pk):
    if not request.user.is_administrador():
        messages.error(request, 'Sin permiso.')
        return redirect('lista_facultades')
    facultad = get_object_or_404(Facultad, pk=pk)
    if request.method == 'POST':
        form = FacultadForm(request.POST, instance=facultad)
        if form.is_valid():
            form.save()
            messages.success(request, 'Facultad actualizada.')
            return redirect('detalle_facultad', pk=pk)
    else:
        form = FacultadForm(instance=facultad)
    return render(request, 'facultades/form_facultad.html', {'form': form, 'titulo': 'Editar Facultad', 'facultad': facultad})
