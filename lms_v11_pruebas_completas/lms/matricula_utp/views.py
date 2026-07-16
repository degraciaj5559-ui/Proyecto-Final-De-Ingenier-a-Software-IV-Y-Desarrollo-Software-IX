from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from cursos.models import Curso, Matricula, PeriodoAcademico
from academico.models import Carrera
from facultades.models import Facultad
from usuarios.models import Usuario
from notificaciones.models import Notificacion

from .models import CitaMatricula, Beca, Pago, MetodoPago, EstadoPago
from .forms import BecaForm, PagoForm
from . import services


def _periodo_activo():
    return PeriodoAcademico.objects.filter(activo=True).order_by('-fecha_inicio').first()


@login_required
def mi_cita_matricula(request):
    """El estudiante ve su cita de matrícula individual para el período activo."""
    if not request.user.is_estudiante():
        messages.error(request, 'Solo los estudiantes tienen cita de matrícula.')
        return redirect('portal_home')

    periodo = _periodo_activo()
    cita = None
    if periodo:
        cita = CitaMatricula.objects.filter(estudiante=request.user, periodo=periodo).first()

    puede_matricular = periodo and services.en_ventana_de_cita_o_general(request.user, periodo)
    return render(request, 'matricula_utp/mi_cita.html', {
        'periodo': periodo, 'cita': cita, 'puede_matricular': puede_matricular,
    })


@login_required
def generar_citas(request):
    """Acción de administrador: genera automáticamente las citas de
    matrícula de todos los estudiantes para el período activo."""
    if not request.user.is_administrador():
        messages.error(request, 'No tienes permiso para generar citas de matrícula.')
        return redirect('portal_home')

    periodo = _periodo_activo()
    if not periodo:
        messages.error(request, 'No hay un período académico activo.')
        return redirect('mi_cita_matricula')

    if request.method == 'POST':
        try:
            citas = services.generar_citas_matricula(periodo)
            messages.success(request, f'Se generaron {len(citas)} citas de matrícula para {periodo}.')
        except ValueError as e:
            messages.error(request, str(e))
        return redirect('mi_cita_matricula')

    return render(request, 'matricula_utp/generar_citas.html', {'periodo': periodo})


@login_required
def armar_horario(request):
    """'Carrito' de matrícula: el estudiante agrega cursos por código de
    grupo. Antes de agregar se valida cupo y choque de horario contra lo
    que ya tiene en el carrito o confirmado."""
    if not request.user.is_estudiante():
        messages.error(request, 'Solo los estudiantes pueden armar su horario.')
        return redirect('portal_home')

    periodo = _periodo_activo()
    if not periodo:
        messages.error(request, 'No hay un período académico activo.')
        return redirect('lista_cursos')

    if periodo.cerrado:
        messages.error(request, 'Este período está cerrado; ya no se puede matricular.')
        return redirect('lista_cursos')

    if not services.en_ventana_de_cita_o_general(request.user, periodo):
        cita = CitaMatricula.objects.filter(estudiante=request.user, periodo=periodo).first()
        if cita:
            messages.error(
                request,
                f'Tu cita de matrícula es el {cita.fecha_hora_inicio:%d/%m/%Y %H:%M}. '
                'Todavía no puedes armar tu horario.'
            )
        else:
            messages.error(request, 'La matrícula para este período aún no está abierta.')
        return redirect('mi_cita_matricula')

    carrito = Matricula.objects.filter(
        estudiante=request.user, curso__periodo=periodo, estado_id__in=('carrito', 'confirmada')
    ).select_related('curso')

    cursos_disponibles = Curso.objects.filter(
        periodo=periodo, activo=True
    ).exclude(
        matriculas__estudiante=request.user, matriculas__estado_id__in=('carrito', 'confirmada')
    ).select_related('docente', 'asignatura', 'grupo')

    return render(request, 'matricula_utp/armar_horario.html', {
        'periodo': periodo, 'carrito': carrito, 'cursos_disponibles': cursos_disponibles,
    })


@login_required
def agregar_al_carrito(request, curso_pk):
    curso = get_object_or_404(Curso, pk=curso_pk)
    if not request.user.is_estudiante():
        messages.error(request, 'Solo los estudiantes pueden matricularse.')
        return redirect('armar_horario')

    periodo = curso.periodo or _periodo_activo()

    if curso.cupos_disponibles() <= 0:
        messages.error(request, f'No hay cupos disponibles en {curso.nombre}. Intenta con otro grupo.')
        return redirect('armar_horario')

    faltantes = services.validar_prerrequisitos(request.user, curso)
    if faltantes:
        nombres = ', '.join(a.nombre for a in faltantes)
        messages.error(request, f'No cumples el/los prerrequisito(s): {nombres}.')
        return redirect('armar_horario')

    choque = services.hay_choque_horario(request.user, curso)
    if choque:
        messages.error(
            request,
            f'{curso.nombre} choca de horario con {choque.nombre}, que ya tienes en tu carrito.'
        )
        return redirect('armar_horario')

    Matricula.objects.update_or_create(
        estudiante=request.user, curso=curso,
        defaults={'activa': True, 'estado_id': 'carrito'}
    )
    messages.success(request, f'{curso.nombre} agregado a tu carrito de matrícula.')
    return redirect('armar_horario')


@login_required
def quitar_del_carrito(request, matricula_pk):
    matricula = get_object_or_404(
        Matricula, pk=matricula_pk, estudiante=request.user, estado_id='carrito'
    )
    matricula.delete()
    messages.info(request, 'Curso quitado del carrito.')
    return redirect('armar_horario')


@login_required
def confirmar_matricula(request):
    """Calcula el recargo por mora (si aplica), descuenta la beca activa
    (si la hay) y muestra el total a pagar antes de confirmar."""
    if not request.user.is_estudiante():
        messages.error(request, 'Solo los estudiantes pueden confirmar matrícula.')
        return redirect('portal_home')

    periodo = _periodo_activo()
    if not periodo:
        messages.error(request, 'No hay un período académico activo.')
        return redirect('armar_horario')

    carrito = Matricula.objects.filter(
        estudiante=request.user, curso__periodo=periodo, estado_id='carrito'
    ).select_related('curso')
    if not carrito.exists():
        messages.info(request, 'Tu carrito está vacío.')
        return redirect('armar_horario')

    porcentaje_recargo = services.calcular_recargo(periodo)
    if porcentaje_recargo is None:
        messages.error(
            request,
            f'Pasaron más de {periodo.dias_recargo_100} días desde el fin de matrícula '
            f'({periodo.fecha_fin_matricula}); ya no se puede matricular por mora.'
        )
        return redirect('armar_horario')

    monto_base = sum((m.curso.creditos * Decimal('25.00') for m in carrito), Decimal('0'))
    monto_recargo = (monto_base * porcentaje_recargo / Decimal('100')).quantize(Decimal('0.01'))

    beca = Beca.objects.filter(estudiante=request.user, periodo=periodo, activa=True).first()
    monto_beca = Decimal('0')
    if beca:
        monto_beca = (monto_base * beca.porcentaje_cobertura / Decimal('100')).quantize(Decimal('0.01'))

    monto_total = max(monto_base + monto_recargo - monto_beca, Decimal('0'))

    if request.method == 'POST':
        form = PagoForm(request.POST, request.FILES)
        if form.is_valid():
            pago = form.save(commit=False)
            pago.estudiante = request.user
            pago.periodo = periodo
            pago.monto_base = monto_base
            pago.porcentaje_recargo = porcentaje_recargo
            pago.monto_recargo = monto_recargo
            pago.monto_beca = monto_beca
            pago.monto_total = monto_total
            pago.estado_id = 'aprobado'  # pago simulado: se aprueba al instante
            pago.save()

            for matricula in carrito:
                matricula.confirmar()

            Notificacion.objects.create(
                usuario=request.user,
                titulo='Matrícula confirmada',
                mensaje=f'Tu matrícula de {periodo.nombre} quedó confirmada. Total pagado: ${monto_total}.',
                tipo_id='info'
            )
            messages.success(request, f'Matrícula confirmada. Total pagado: ${monto_total}.')
            return redirect('mis_cursos')
    else:
        form = PagoForm()

    return render(request, 'matricula_utp/confirmar_matricula.html', {
        'periodo': periodo, 'carrito': carrito, 'form': form,
        'monto_base': monto_base, 'porcentaje_recargo': porcentaje_recargo,
        'monto_recargo': monto_recargo, 'beca': beca, 'monto_beca': monto_beca,
        'monto_total': monto_total,
    })


@login_required
def mis_pagos(request):
    pagos = Pago.objects.filter(estudiante=request.user).select_related('periodo', 'metodo', 'estado')
    return render(request, 'matricula_utp/mis_pagos.html', {'pagos': pagos})


@login_required
def lista_becas(request):
    if not (request.user.is_administrador() or request.user.is_docente()):
        messages.error(request, 'No tienes permiso para ver becas.')
        return redirect('portal_home')
    becas = Beca.objects.select_related('estudiante', 'tipo', 'periodo')
    return render(request, 'matricula_utp/lista_becas.html', {'becas': becas})


@login_required
def crear_beca(request):
    if not request.user.is_administrador():
        messages.error(request, 'Solo un administrador puede otorgar becas.')
        return redirect('lista_becas')
    if request.method == 'POST':
        form = BecaForm(request.POST, request.FILES)
        if form.is_valid():
            beca = form.save(commit=False)
            beca.aprobada_por = request.user
            beca.save()
            messages.success(request, f'Beca otorgada a {beca.estudiante.get_full_name()}.')
            return redirect('lista_becas')
    else:
        form = BecaForm()
    return render(request, 'matricula_utp/form_beca.html', {'form': form})


@login_required
def listado_estudiantes(request):
    """Listado de estudiantes por facultad/carrera, ya establecido a
    partir de la carrera oficial del estudiante (Usuario.carrera), con
    visibilidad distinta según el rol:
      - administrador: ve todas las facultades y carreras.
      - docente: solo ve las carreras de los cursos que imparte.
      - estudiante: sin acceso a este listado institucional.
    """
    if request.user.is_estudiante():
        messages.error(request, 'No tienes permiso para ver este listado.')
        return redirect('portal_home')

    if request.user.is_administrador():
        facultades = Facultad.objects.filter(activa=True).prefetch_related('carreras')
    else:
        carrera_ids = Curso.objects.filter(
            docente=request.user
        ).values_list('asignatura__carrera_id', flat=True).distinct()
        facultades = Facultad.objects.filter(
            carreras__id__in=carrera_ids
        ).distinct().prefetch_related('carreras')

    carrera_id = request.GET.get('carrera')
    estudiantes = None
    carrera_seleccionada = None
    if carrera_id:
        qs_carreras = Carrera.objects.filter(facultad__in=facultades)
        carrera_seleccionada = get_object_or_404(qs_carreras, pk=carrera_id)
        estudiantes = Usuario.objects.filter(
            rol_id='estudiante', carrera=carrera_seleccionada
        ).order_by('last_name', 'first_name')

    return render(request, 'matricula_utp/listado_estudiantes.html', {
        'facultades': facultades,
        'carrera_seleccionada': carrera_seleccionada,
        'estudiantes': estudiantes,
    })
