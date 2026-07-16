from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Carrera, Anio, Grupo, Asignatura, HorarioDia
from .forms import CarreraForm, GrupoForm, AsignaturaForm, HorarioDiaForm
from cursos.models import Curso, Matricula


# ── HORARIO ────────────────────────────────────────────────────────────────

ORDEN_DIAS = ['lunes', 'martes', 'miercoles', 'jueves', 'viernes', 'sabado']
NOMBRE_DIAS = {
    'lunes': 'Lunes', 'martes': 'Martes', 'miercoles': 'Miércoles',
    'jueves': 'Jueves', 'viernes': 'Viernes', 'sabado': 'Sábado',
}


@login_required
def mi_horario(request):
    user = request.user
    horarios_por_dia = {d: [] for d in ORDEN_DIAS}

    if user.is_estudiante():
        matriculas = Matricula.objects.filter(
            estudiante=user, activa=True
        ).select_related('curso__docente', 'curso__asignatura', 'curso__grupo')
        cursos = [m.curso for m in matriculas]
    elif user.is_docente():
        cursos = Curso.objects.filter(
            docente=user, activo=True
        ).select_related('asignatura', 'grupo')
    else:
        cursos = Curso.objects.filter(activo=True).select_related('asignatura', 'grupo', 'docente')

    for curso in cursos:
        for h in curso.horarios.all().order_by('hora_inicio'):
            horarios_por_dia[h.dia_id].append({
                'horario': h,
                'curso': curso,
            })

    # Solo días con clases
    dias_con_clases = [
        {'dia': d, 'nombre': NOMBRE_DIAS[d], 'entradas': horarios_por_dia[d]}
        for d in ORDEN_DIAS if horarios_por_dia[d]
    ]

    return render(request, 'academico/horario.html', {
        'dias_con_clases': dias_con_clases,
        'todos_los_dias': [{'dia': d, 'nombre': NOMBRE_DIAS[d]} for d in ORDEN_DIAS],
    })


@login_required
def gestionar_horario_curso(request, curso_pk):
    if not (request.user.is_administrador() or request.user.is_docente()):
        messages.error(request, 'Sin permiso.')
        return redirect('mi_horario')
    curso = get_object_or_404(Curso, pk=curso_pk)
    horarios = curso.horarios.all().order_by('dia', 'hora_inicio')

    if request.method == 'POST':
        form = HorarioDiaForm(request.POST)
        if form.is_valid():
            h = form.save(commit=False)
            h.curso = curso
            h.save()
            messages.success(request, 'Horario agregado.')
            return redirect('gestionar_horario_curso', curso_pk=curso_pk)
    else:
        form = HorarioDiaForm()

    return render(request, 'academico/gestionar_horario.html', {
        'curso': curso, 'horarios': horarios, 'form': form,
    })


@login_required
def eliminar_horario(request, pk):
    h = get_object_or_404(HorarioDia, pk=pk)
    curso_pk = h.curso.pk
    h.delete()
    messages.success(request, 'Horario eliminado.')
    return redirect('gestionar_horario_curso', curso_pk=curso_pk)


# ── CARRERAS ───────────────────────────────────────────────────────────────

@login_required
def lista_carreras(request):
    if not request.user.is_administrador():
        messages.error(request, 'Sin permiso.')
        return redirect('dashboard')
    carreras = Carrera.objects.prefetch_related('grupos', 'asignaturas').all()
    return render(request, 'academico/lista_carreras.html', {'carreras': carreras})


@login_required
def crear_carrera(request):
    if not request.user.is_administrador():
        return redirect('lista_carreras')
    if request.method == 'POST':
        form = CarreraForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Carrera creada.')
            return redirect('lista_carreras')
    else:
        form = CarreraForm()
    return render(request, 'academico/form_carrera.html', {'form': form, 'titulo': 'Nueva Carrera'})


@login_required
def editar_carrera(request, pk):
    carrera = get_object_or_404(Carrera, pk=pk)
    if not request.user.is_administrador():
        return redirect('lista_carreras')
    if request.method == 'POST':
        form = CarreraForm(request.POST, instance=carrera)
        if form.is_valid():
            form.save()
            messages.success(request, 'Carrera actualizada.')
            return redirect('lista_carreras')
    else:
        form = CarreraForm(instance=carrera)
    return render(request, 'academico/form_carrera.html', {'form': form, 'titulo': 'Editar Carrera'})


# ── GRUPOS ─────────────────────────────────────────────────────────────────

@login_required
def lista_grupos(request):
    if not request.user.is_administrador():
        messages.error(request, 'Sin permiso.')
        return redirect('dashboard')
    carrera_id = request.GET.get('carrera')
    anio_id = request.GET.get('anio')
    grupos = Grupo.objects.select_related('carrera', 'anio').all()
    if carrera_id:
        grupos = grupos.filter(carrera_id=carrera_id)
    if anio_id:
        grupos = grupos.filter(anio_id=anio_id)
    carreras = Carrera.objects.filter(activa=True)
    anios = Anio.objects.all()
    return render(request, 'academico/lista_grupos.html', {
        'grupos': grupos, 'carreras': carreras, 'anios': anios,
        'carrera_sel': carrera_id, 'anio_sel': anio_id,
    })


@login_required
def crear_grupo(request):
    if not request.user.is_administrador():
        return redirect('lista_grupos')
    if request.method == 'POST':
        form = GrupoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Grupo creado.')
            return redirect('lista_grupos')
    else:
        form = GrupoForm()
    return render(request, 'academico/form_grupo.html', {'form': form, 'titulo': 'Nuevo Grupo'})


@login_required
def editar_grupo(request, pk):
    grupo = get_object_or_404(Grupo, pk=pk)
    if not request.user.is_administrador():
        return redirect('lista_grupos')
    if request.method == 'POST':
        form = GrupoForm(request.POST, instance=grupo)
        if form.is_valid():
            form.save()
            messages.success(request, 'Grupo actualizado.')
            return redirect('lista_grupos')
    else:
        form = GrupoForm(instance=grupo)
    return render(request, 'academico/form_grupo.html', {'form': form, 'titulo': 'Editar Grupo'})


@login_required
def detalle_grupo(request, pk):
    grupo = get_object_or_404(Grupo, pk=pk)
    cursos = Curso.objects.filter(grupo=grupo, activo=True).select_related('docente', 'asignatura', 'periodo')
    return render(request, 'academico/detalle_grupo.html', {'grupo': grupo, 'cursos': cursos})


# ── ASIGNATURAS ────────────────────────────────────────────────────────────

@login_required
def lista_asignaturas(request):
    periodo_id = request.GET.get('periodo')
    carrera_id = request.GET.get('carrera')
    anio_id    = request.GET.get('anio')
    turno      = request.GET.get('turno')
    grupo_id   = request.GET.get('grupo')

    asignaturas = Asignatura.objects.select_related('carrera', 'anio').all()

    if carrera_id:
        asignaturas = asignaturas.filter(carrera_id=carrera_id)
    if anio_id:
        asignaturas = asignaturas.filter(anio_id=anio_id)

    # Filtro por período: asignaturas cuya carrera tiene ese período
    if periodo_id:
        asignaturas = asignaturas.filter(carrera__periodo_id=periodo_id)

    # Filtro por turno o grupo: a través de los cursos asociados
    if turno:
        asignaturas = asignaturas.filter(cursos__grupo__turno=turno).distinct()
    if grupo_id:
        asignaturas = asignaturas.filter(cursos__grupo_id=grupo_id).distinct()

    from cursos.models import PeriodoAcademico
    periodos = PeriodoAcademico.objects.all().order_by('-fecha_inicio')
    carreras = Carrera.objects.filter(activa=True)
    anios    = Anio.objects.all()
    grupos   = Grupo.objects.filter(activo=True).select_related('carrera', 'anio')
    turnos   = [('matutino','Matutino'),('vespertino','Vespertino'),('nocturno','Nocturno')]

    return render(request, 'academico/lista_asignaturas.html', {
        'asignaturas': asignaturas,
        'periodos': periodos, 'carreras': carreras,
        'anios': anios, 'grupos': grupos, 'turnos': turnos,
        'carrera_sel': carrera_id, 'anio_sel': anio_id,
        'periodo_sel': periodo_id, 'turno_sel': turno, 'grupo_sel': grupo_id,
    })


@login_required
def crear_asignatura(request):
    if not request.user.is_administrador():
        messages.error(request, 'Sin permiso.')
        return redirect('lista_asignaturas')
    if request.method == 'POST':
        form = AsignaturaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Asignatura creada.')
            return redirect('lista_asignaturas')
    else:
        form = AsignaturaForm()
    return render(request, 'academico/form_asignatura.html', {'form': form, 'titulo': 'Nueva Asignatura'})


@login_required
def editar_asignatura(request, pk):
    asignatura = get_object_or_404(Asignatura, pk=pk)
    if not request.user.is_administrador():
        return redirect('lista_asignaturas')
    if request.method == 'POST':
        form = AsignaturaForm(request.POST, instance=asignatura)
        if form.is_valid():
            form.save()
            messages.success(request, 'Asignatura actualizada.')
            return redirect('lista_asignaturas')
    else:
        form = AsignaturaForm(instance=asignatura)
    return render(request, 'academico/form_asignatura.html', {'form': form, 'titulo': 'Editar Asignatura'})


# ── AÑOS ───────────────────────────────────────────────────────────────────

@login_required
def lista_anios(request):
    if not request.user.is_administrador():
        messages.error(request, 'Sin permiso.')
        return redirect('dashboard')
    from django.db.models import Count
    anios = Anio.objects.annotate(
        total_grupos=Count('grupos', distinct=True),
        total_asignaturas=Count('asignaturas', distinct=True),
    ).all()

    periodo_id = request.GET.get('periodo')
    carrera_id = request.GET.get('carrera')
    turno      = request.GET.get('turno')
    grupo_id   = request.GET.get('grupo')

    from cursos.models import PeriodoAcademico
    periodos = PeriodoAcademico.objects.all().order_by('-fecha_inicio')
    carreras = Carrera.objects.filter(activa=True)
    grupos   = Grupo.objects.filter(activo=True).select_related('carrera', 'anio')
    turnos   = [('matutino','Matutino'),('vespertino','Vespertino'),('nocturno','Nocturno')]

    asignaturas_qs = Asignatura.objects.select_related('carrera', 'anio').all()
    if periodo_id:
        asignaturas_qs = asignaturas_qs.filter(carrera__periodo_id=periodo_id)
    if carrera_id:
        asignaturas_qs = asignaturas_qs.filter(carrera_id=carrera_id)
    if turno:
        asignaturas_qs = asignaturas_qs.filter(cursos__grupo__turno=turno).distinct()
    if grupo_id:
        asignaturas_qs = asignaturas_qs.filter(cursos__grupo_id=grupo_id).distinct()

    asigs_por_anio = {}
    for asig in asignaturas_qs:
        key = asig.anio_id
        if key not in asigs_por_anio:
            asigs_por_anio[key] = []
        asigs_por_anio[key].append(asig)

    return render(request, 'academico/lista_anios.html', {
        'anios': anios,
        'asigs_por_anio': asigs_por_anio,
        'periodos': periodos, 'carreras': carreras,
        'grupos': grupos, 'turnos': turnos,
        'periodo_sel': periodo_id, 'carrera_sel': carrera_id,
        'turno_sel': turno, 'grupo_sel': grupo_id,
    })



@login_required
def crear_anio(request):
    if not request.user.is_administrador():
        return redirect('lista_anios')
    from .forms import AnioForm
    if request.method == 'POST':
        form = AnioForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Año académico creado.')
            return redirect('lista_anios')
    else:
        form = AnioForm()
    return render(request, 'academico/form_anio.html', {'form': form, 'titulo': 'Nuevo Año'})


@login_required
def editar_anio(request, pk):
    anio = get_object_or_404(Anio, pk=pk)
    if not request.user.is_administrador():
        return redirect('lista_anios')
    from .forms import AnioForm
    if request.method == 'POST':
        form = AnioForm(request.POST, instance=anio)
        if form.is_valid():
            form.save()
            messages.success(request, 'Año actualizado.')
            return redirect('lista_anios')
    else:
        form = AnioForm(instance=anio)
    return render(request, 'academico/form_anio.html', {'form': form, 'titulo': 'Editar Año'})


@login_required
def eliminar_anio(request, pk):
    if not request.user.is_administrador():
        return redirect('lista_anios')
    anio = get_object_or_404(Anio, pk=pk)
    anio.delete()
    messages.success(request, 'Año eliminado.')
    return redirect('lista_anios')


# ── CONFIGURACIÓN ACADÉMICA (panel paso a paso) ────────────────────────────

@login_required
def configuracion_academica(request):
    if not request.user.is_administrador():
        messages.error(request, 'Solo el administrador puede acceder a esta sección.')
        return redirect('dashboard')

    from cursos.models import Curso
    stats = {
        'anios':       Anio.objects.count(),
        'carreras':    Carrera.objects.count(),
        'grupos':      Grupo.objects.count(),
        'asignaturas': Asignatura.objects.count(),
        'cursos':      Curso.objects.count(),
    }
    # Últimos creados
    recientes = {
        'carreras':    Carrera.objects.order_by('-id')[:3],
        'grupos':      Grupo.objects.select_related('carrera', 'anio').order_by('-id')[:3],
        'asignaturas': Asignatura.objects.select_related('carrera', 'anio').order_by('-id')[:3],
        'anios':       Anio.objects.order_by('numero'),
    }
    return render(request, 'academico/configuracion.html', {
        'stats': stats, 'recientes': recientes,
    })
