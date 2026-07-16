from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from django.http import HttpResponseForbidden, HttpResponse, JsonResponse
from django.contrib.contenttypes.models import ContentType
import random
import difflib

from cursos.models import Curso, Matricula
from notificaciones.models import Notificacion
from usuarios.models import Usuario
from .models import (
    Tema, Recurso, Tarea, EntregaTarea,
    Foro, Discusion, MensajeForo,
    Cuestionario, Pregunta, OpcionPregunta, IntentoCuestionario, RespuestaPregunta,
    EventoCalendario,
    Conversacion, MensajePrivado,
    SesionAsistencia, RegistroAsistencia, EstadoAsistencia,
    ProgresoPaquete, TerminoGlosario,
    Rubrica, CriterioRubrica, CalificacionCriterio, SimilitudEntrega,
    Taller, EntregaTaller, AsignacionRevision, RevisionPar, CalificacionCriterioTaller,
    GrupoCurso, MiembroGrupoCurso,
    RequisitoAcceso, requisitos_de, usuario_cumple_requisitos,
    PlataformaVideo, SesionVirtual,
)
from .forms import (
    TemaForm, RecursoForm, TareaForm, EntregaTareaForm, CalificarEntregaForm,
    ForoForm, DiscusionForm, MensajeForoForm,
    CuestionarioForm, PreguntaForm, OpcionFormSet,
    EventoCalendarioForm, MensajePrivadoForm,
    SesionAsistenciaForm, RegistroAsistenciaFormSet,
    TerminoGlosarioForm, RubricaForm, CriterioFormSet, CalificacionRubricaForm,
    TallerForm, EntregaTallerForm, RevisionParForm,
    GrupoCursoForm, RequisitoAccesoForm, SesionVirtualForm,
)

_MODELOS_CON_REQUISITO = {'tema': Tema, 'recurso': Recurso, 'tarea': Tarea, 'cuestionario': Cuestionario}


# ══════════════════════════════════════════════════════════════════
# Helpers de acceso al curso (mismo criterio que cursos/evaluaciones)
# ══════════════════════════════════════════════════════════════════

def _get_curso_o_403(request, curso_pk, solo_gestion=False):
    curso = get_object_or_404(Curso, pk=curso_pk)
    user = request.user
    es_docente_curso = curso.docente_id == user.id
    es_admin = user.is_administrador()
    if solo_gestion:
        if not (es_docente_curso or es_admin):
            return curso, False
        return curso, True
    if user.is_estudiante():
        matriculado = Matricula.objects.filter(estudiante=user, curso=curso, activa=True).exists()
        return curso, (matriculado or es_admin)
    return curso, (es_docente_curso or es_admin)


def _notificar_curso(curso, titulo, mensaje, excluir=None):
    for m in Matricula.objects.filter(curso=curso, activa=True).exclude(estudiante=excluir):
        Notificacion.objects.create(usuario=m.estudiante, titulo=titulo, mensaje=mensaje, tipo_id='info')


# ══════════════════════════════════════════════════════════════════
# 1. AULA VIRTUAL DEL CURSO (temas + recursos + accesos a tareas/foros/etc.)
# ══════════════════════════════════════════════════════════════════

@login_required
def aula_curso(request, curso_pk):
    curso, permitido = _get_curso_o_403(request, curso_pk)
    if not permitido:
        messages.error(request, 'No tienes acceso al aula virtual de este curso.')
        return redirect('lista_cursos')

    puede_gestionar = request.user.is_administrador() or curso.docente_id == request.user.id
    temas = curso.temas.prefetch_related('recursos', 'tareas', 'cuestionarios')
    tareas = curso.tareas.select_related('tema').order_by('fecha_entrega')
    cuestionarios = curso.cuestionarios.select_related('tema').order_by('-fecha_creacion')
    foros = curso.foros.all()
    talleres = curso.talleres.all()
    sesiones_virtuales = curso.sesiones_virtuales.filter(fecha_hora__gte=timezone.now()).order_by('fecha_hora')[:5]

    entregas_por_tarea = {}
    if request.user.is_estudiante():
        entregas_por_tarea = {
            e.tarea_id: e for e in EntregaTarea.objects.filter(tarea__curso=curso, estudiante=request.user)
        }
        for tema in temas:
            tema.bloqueado = not usuario_cumple_requisitos(request.user, tema)
    else:
        for tema in temas:
            tema.bloqueado = False

    return render(request, 'aula_virtual/aula_curso.html', {
        'curso': curso, 'temas': temas, 'tareas': tareas, 'cuestionarios': cuestionarios,
        'foros': foros, 'talleres': talleres, 'sesiones_virtuales': sesiones_virtuales,
        'puede_gestionar': puede_gestionar, 'entregas_por_tarea': entregas_por_tarea,
    })


@login_required
def crear_tema(request, curso_pk):
    curso, puede = _get_curso_o_403(request, curso_pk, solo_gestion=True)
    if not puede:
        messages.error(request, 'Sin permiso para editar contenido de este curso.')
        return redirect('aula_curso', curso_pk=curso.pk)
    if request.method == 'POST':
        form = TemaForm(request.POST)
        if form.is_valid():
            tema = form.save(commit=False)
            tema.curso = curso
            tema.save()
            messages.success(request, f'Tema "{tema.titulo}" creado.')
            return redirect('aula_curso', curso_pk=curso.pk)
    else:
        form = TemaForm()
    return render(request, 'aula_virtual/form_simple.html', {
        'form': form, 'titulo': 'Nuevo tema', 'curso': curso,
    })


@login_required
def crear_recurso(request, tema_pk):
    tema = get_object_or_404(Tema, pk=tema_pk)
    curso, puede = _get_curso_o_403(request, tema.curso_id, solo_gestion=True)
    if not puede:
        messages.error(request, 'Sin permiso para editar contenido de este curso.')
        return redirect('aula_curso', curso_pk=curso.pk)
    if request.method == 'POST':
        form = RecursoForm(request.POST, request.FILES)
        if form.is_valid():
            recurso = form.save(commit=False)
            recurso.tema = tema
            recurso.publicado_por = request.user
            recurso.save()
            if recurso.tipo_id == 'paquete_interactivo':
                try:
                    recurso.extraer_paquete()
                except Exception:
                    messages.warning(request, 'El recurso se guardó, pero no se pudo extraer el paquete .zip automáticamente. Verifica que sea un SCORM/H5P válido.')
            _notificar_curso(curso, 'Nuevo material publicado', f'{tema.titulo}: {recurso.titulo}')
            messages.success(request, f'Recurso "{recurso.titulo}" publicado.')
            return redirect('aula_curso', curso_pk=curso.pk)
    else:
        form = RecursoForm()
    return render(request, 'aula_virtual/form_simple.html', {
        'form': form, 'titulo': f'Nuevo recurso en "{tema.titulo}"', 'curso': curso,
    })


@login_required
def ver_recurso(request, pk):
    """Vista dedicada para recursos tipo 'Página' (HTML embebido) y
    'Paquete interactivo' (SCORM/H5P servido en iframe con puente de
    progreso vía postMessage)."""
    recurso = get_object_or_404(Recurso, pk=pk)
    curso, permitido = _get_curso_o_403(request, recurso.tema.curso_id)
    if not permitido:
        return HttpResponseForbidden('Sin acceso.')
    if not usuario_cumple_requisitos(request.user, recurso):
        messages.error(request, 'Aún no cumples los requisitos para ver este contenido.')
        return redirect('aula_curso', curso_pk=curso.pk)

    progreso = None
    if request.user.is_estudiante() and recurso.tipo_id == 'paquete_interactivo':
        progreso, _ = ProgresoPaquete.objects.get_or_create(recurso=recurso, estudiante=request.user)

    return render(request, 'aula_virtual/ver_recurso.html', {
        'recurso': recurso, 'curso': curso, 'progreso': progreso,
    })


@login_required
def registrar_progreso_paquete(request, pk):
    """Endpoint AJAX llamado por el puente postMessage del paquete
    SCORM/H5P embebido para guardar avance/puntuación del estudiante."""
    if request.method != 'POST' or not request.user.is_estudiante():
        return JsonResponse({'ok': False}, status=403)
    recurso = get_object_or_404(Recurso, pk=pk)
    completado = request.POST.get('completado') == '1'
    puntuacion = request.POST.get('puntuacion') or None
    progreso, _ = ProgresoPaquete.objects.update_or_create(
        recurso=recurso, estudiante=request.user,
        defaults={'completado': completado, 'puntuacion': puntuacion}
    )
    return JsonResponse({'ok': True, 'completado': progreso.completado, 'puntuacion': str(progreso.puntuacion or '')})


# ══════════════════════════════════════════════════════════════════
# 2. TAREAS
# ══════════════════════════════════════════════════════════════════

@login_required
def crear_tarea(request, curso_pk):
    curso, puede = _get_curso_o_403(request, curso_pk, solo_gestion=True)
    if not puede:
        messages.error(request, 'Sin permiso para crear tareas en este curso.')
        return redirect('aula_curso', curso_pk=curso.pk)
    if request.method == 'POST':
        form = TareaForm(request.POST, request.FILES, curso=curso, usuario=request.user)
        if form.is_valid():
            tarea = form.save(commit=False)
            tarea.curso = curso
            tarea.creado_por = request.user
            tarea.save()
            _notificar_curso(
                curso, 'Nueva tarea asignada',
                f'{curso.nombre}: "{tarea.titulo}" — entrega {tarea.fecha_entrega:%d/%m/%Y %H:%M}'
            )
            messages.success(request, f'Tarea "{tarea.titulo}" creada.')
            return redirect('aula_curso', curso_pk=curso.pk)
    else:
        form = TareaForm(curso=curso, usuario=request.user)
    return render(request, 'aula_virtual/form_simple.html', {
        'form': form, 'titulo': 'Nueva tarea', 'curso': curso,
    })


@login_required
def detalle_tarea(request, pk):
    tarea = get_object_or_404(Tarea, pk=pk)
    curso, permitido = _get_curso_o_403(request, tarea.curso_id)
    if not permitido:
        return HttpResponseForbidden('Sin acceso.')

    puede_gestionar = request.user.is_administrador() or curso.docente_id == request.user.id
    mi_entrega = None
    form_entrega = None

    if request.user.is_estudiante():
        mi_entrega = EntregaTarea.objects.filter(tarea=tarea, estudiante=request.user).first()
        if request.method == 'POST' and 'entregar' in request.POST:
            if not tarea.permite_entrega_tardia and timezone.now() > tarea.fecha_entrega:
                messages.error(request, 'Esta tarea ya no admite entregas tardías.')
                return redirect('detalle_tarea', pk=pk)
            form_entrega = EntregaTareaForm(request.POST, request.FILES, instance=mi_entrega)
            if form_entrega.is_valid():
                entrega = form_entrega.save(commit=False)
                entrega.tarea = tarea
                entrega.estudiante = request.user
                entrega.estado_id = 'tarde' if timezone.now() > tarea.fecha_entrega else 'entregada'
                entrega.save()
                if curso.docente_id:
                    Notificacion.objects.create(
                        usuario=curso.docente, titulo='Nueva entrega recibida',
                        mensaje=f'{request.user.get_full_name()} entregó "{tarea.titulo}"', tipo_id='info'
                    )
                messages.success(request, 'Entrega guardada correctamente.')
                return redirect('detalle_tarea', pk=pk)
        else:
            form_entrega = EntregaTareaForm(instance=mi_entrega)

    entregas = None
    if puede_gestionar:
        entregas = tarea.entregas.select_related('estudiante').order_by('estudiante__first_name')

    return render(request, 'aula_virtual/detalle_tarea.html', {
        'tarea': tarea, 'curso': curso, 'puede_gestionar': puede_gestionar,
        'mi_entrega': mi_entrega, 'form_entrega': form_entrega, 'entregas': entregas,
    })


@login_required
def calificar_entrega(request, entrega_pk):
    entrega = get_object_or_404(EntregaTarea, pk=entrega_pk)
    curso = entrega.tarea.curso
    _, puede = _get_curso_o_403(request, curso.pk, solo_gestion=True)
    if not puede:
        return HttpResponseForbidden('Sin permiso para calificar.')
    if request.method == 'POST':
        form = CalificarEntregaForm(request.POST, instance=entrega)
        if form.is_valid():
            entrega.calificar(form.cleaned_data['nota'], form.cleaned_data['comentario_docente'])
            Notificacion.objects.create(
                usuario=entrega.estudiante, titulo='Tarea calificada',
                mensaje=f'"{entrega.tarea.titulo}": {entrega.nota} pts', tipo_id='success'
            )
            messages.success(request, 'Calificación registrada.')
            return redirect('detalle_tarea', pk=entrega.tarea_id)
    else:
        form = CalificarEntregaForm(instance=entrega)
    return render(request, 'aula_virtual/form_simple.html', {
        'form': form, 'titulo': f'Calificar entrega — {entrega.estudiante.get_full_name()}', 'curso': curso,
    })


@login_required
def calificar_con_rubrica(request, entrega_pk):
    entrega = get_object_or_404(EntregaTarea, pk=entrega_pk)
    curso = entrega.tarea.curso
    _, puede = _get_curso_o_403(request, curso.pk, solo_gestion=True)
    if not puede or not entrega.tarea.rubrica_id:
        return HttpResponseForbidden('Sin permiso o esta tarea no tiene rúbrica.')
    criterios = entrega.tarea.rubrica.criterios.all()
    if request.method == 'POST':
        form = CalificacionRubricaForm(request.POST, criterios=criterios)
        if form.is_valid():
            nota = entrega.calificar_con_rubrica(
                form.puntos_por_criterio(), form.cleaned_data['comentario_docente']
            )
            Notificacion.objects.create(
                usuario=entrega.estudiante, titulo='Tarea calificada (rúbrica)',
                mensaje=f'"{entrega.tarea.titulo}": {nota} pts', tipo_id='success'
            )
            messages.success(request, f'Calificación registrada con rúbrica: {nota}.')
            return redirect('detalle_tarea', pk=entrega.tarea_id)
    else:
        form = CalificacionRubricaForm(criterios=criterios)
    return render(request, 'aula_virtual/calificar_rubrica.html', {
        'form': form, 'entrega': entrega, 'curso': curso,
    })


@login_required
def verificar_similitud(request, tarea_pk):
    """Compara el texto de todas las entregas de una tarea entre sí
    (difflib.SequenceMatcher) y guarda los porcentajes en
    SimilitudEntrega. Solo procesa archivos de texto plano (.txt/.md);
    otros formatos se omiten con una nota — no es un motor de detección
    de plagio contra fuentes externas/internet, sino un apoyo rápido
    para detectar coincidencias sospechosas entre compañeros de curso."""
    tarea = get_object_or_404(Tarea, pk=tarea_pk)
    curso, puede = _get_curso_o_403(request, tarea.curso_id, solo_gestion=True)
    if not puede:
        return HttpResponseForbidden('Sin permiso.')

    entregas = list(tarea.entregas.select_related('estudiante'))
    textos = {}
    omitidas = []
    for e in entregas:
        nombre = e.archivo.name.lower()
        if nombre.endswith(('.txt', '.md', '.csv', '.py', '.html', '.js', '.json')):
            try:
                with e.archivo.open('r') as f:
                    textos[e.id] = f.read()
            except Exception:
                omitidas.append(e)
        else:
            omitidas.append(e)

    calculadas = 0
    ids = list(textos.keys())
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a_id, b_id = sorted([ids[i], ids[j]])
            ratio = difflib.SequenceMatcher(None, textos[a_id], textos[b_id]).ratio() * 100
            SimilitudEntrega.objects.update_or_create(
                tarea=tarea, entrega_a_id=a_id, entrega_b_id=b_id,
                defaults={'porcentaje': round(ratio, 2)}
            )
            calculadas += 1

    if omitidas:
        messages.info(request, f'{len(omitidas)} entrega(s) no se compararon por no ser archivos de texto plano.')
    messages.success(request, f'Similitud calculada para {calculadas} pares de entregas.')
    return redirect('resultado_similitud', tarea_pk=tarea.pk)


@login_required
def resultado_similitud(request, tarea_pk):
    tarea = get_object_or_404(Tarea, pk=tarea_pk)
    curso, puede = _get_curso_o_403(request, tarea.curso_id, solo_gestion=True)
    if not puede:
        return HttpResponseForbidden('Sin permiso.')
    resultados = SimilitudEntrega.objects.filter(tarea=tarea).select_related(
        'entrega_a__estudiante', 'entrega_b__estudiante'
    )
    return render(request, 'aula_virtual/resultado_similitud.html', {
        'tarea': tarea, 'curso': curso, 'resultados': resultados,
    })


# ══════════════════════════════════════════════════════════════════
# 3. FOROS
# ══════════════════════════════════════════════════════════════════

@login_required
def crear_foro(request, curso_pk):
    curso, puede = _get_curso_o_403(request, curso_pk, solo_gestion=True)
    if not puede:
        messages.error(request, 'Sin permiso para crear foros en este curso.')
        return redirect('aula_curso', curso_pk=curso.pk)
    if request.method == 'POST':
        form = ForoForm(request.POST)
        if form.is_valid():
            foro = form.save(commit=False)
            foro.curso = curso
            foro.creado_por = request.user
            foro.save()
            messages.success(request, f'Foro "{foro.titulo}" creado.')
            return redirect('aula_curso', curso_pk=curso.pk)
    else:
        form = ForoForm()
    return render(request, 'aula_virtual/form_simple.html', {'form': form, 'titulo': 'Nuevo foro', 'curso': curso})


@login_required
def detalle_foro(request, pk):
    foro = get_object_or_404(Foro, pk=pk)
    curso, permitido = _get_curso_o_403(request, foro.curso_id)
    if not permitido:
        return HttpResponseForbidden('Sin acceso.')
    discusiones = foro.discusiones.select_related('creado_por')
    return render(request, 'aula_virtual/detalle_foro.html', {'foro': foro, 'curso': curso, 'discusiones': discusiones})


@login_required
def crear_discusion(request, foro_pk):
    foro = get_object_or_404(Foro, pk=foro_pk)
    curso, permitido = _get_curso_o_403(request, foro.curso_id)
    if not permitido:
        return HttpResponseForbidden('Sin acceso.')
    if request.method == 'POST':
        form = DiscusionForm(request.POST)
        if form.is_valid():
            discusion = form.save(commit=False)
            discusion.foro = foro
            discusion.creado_por = request.user
            discusion.save()
            MensajeForo.objects.create(
                discusion=discusion, autor=request.user, contenido=form.cleaned_data['mensaje_inicial']
            )
            messages.success(request, 'Discusión creada.')
            return redirect('detalle_discusion', pk=discusion.pk)
    else:
        form = DiscusionForm()
    return render(request, 'aula_virtual/form_simple.html', {'form': form, 'titulo': 'Nueva discusión', 'curso': curso})


@login_required
def detalle_discusion(request, pk):
    discusion = get_object_or_404(Discusion, pk=pk)
    curso, permitido = _get_curso_o_403(request, discusion.foro.curso_id)
    if not permitido:
        return HttpResponseForbidden('Sin acceso.')
    mensajes = discusion.mensajes.select_related('autor').order_by('fecha_creacion')

    form = None
    if not discusion.cerrado:
        if request.method == 'POST':
            form = MensajeForoForm(request.POST)
            if form.is_valid():
                mensaje = form.save(commit=False)
                mensaje.discusion = discusion
                mensaje.autor = request.user
                mensaje.save()
                return redirect('detalle_discusion', pk=pk)
        else:
            form = MensajeForoForm()

    return render(request, 'aula_virtual/detalle_discusion.html', {
        'discusion': discusion, 'curso': curso, 'mensajes': mensajes, 'form': form,
    })


# ══════════════════════════════════════════════════════════════════
# 4. CUESTIONARIOS
# ══════════════════════════════════════════════════════════════════

@login_required
def crear_cuestionario(request, curso_pk):
    curso, puede = _get_curso_o_403(request, curso_pk, solo_gestion=True)
    if not puede:
        messages.error(request, 'Sin permiso para crear cuestionarios en este curso.')
        return redirect('aula_curso', curso_pk=curso.pk)
    if request.method == 'POST':
        form = CuestionarioForm(request.POST, curso=curso)
        if form.is_valid():
            cuestionario = form.save(commit=False)
            cuestionario.curso = curso
            cuestionario.creado_por = request.user
            cuestionario.save()
            messages.success(request, f'Cuestionario "{cuestionario.titulo}" creado. Ahora agrega preguntas.')
            return redirect('gestionar_preguntas', pk=cuestionario.pk)
    else:
        form = CuestionarioForm(curso=curso)
    return render(request, 'aula_virtual/form_simple.html', {'form': form, 'titulo': 'Nuevo cuestionario', 'curso': curso})


@login_required
def gestionar_preguntas(request, pk):
    cuestionario = get_object_or_404(Cuestionario, pk=pk)
    curso, puede = _get_curso_o_403(request, cuestionario.curso_id, solo_gestion=True)
    if not puede:
        return HttpResponseForbidden('Sin permiso.')
    if request.method == 'POST':
        form = PreguntaForm(request.POST)
        if form.is_valid():
            pregunta = form.save(commit=False)
            pregunta.cuestionario = cuestionario
            pregunta.save()
            messages.success(request, 'Pregunta agregada. Define sus opciones abajo.')
            return redirect('editar_opciones', pregunta_pk=pregunta.pk)
    else:
        form = PreguntaForm()
    preguntas = cuestionario.preguntas.prefetch_related('opciones')
    return render(request, 'aula_virtual/gestionar_preguntas.html', {
        'cuestionario': cuestionario, 'curso': curso, 'form': form, 'preguntas': preguntas,
    })


@login_required
def editar_opciones(request, pregunta_pk):
    pregunta = get_object_or_404(Pregunta, pk=pregunta_pk)
    curso, puede = _get_curso_o_403(request, pregunta.cuestionario.curso_id, solo_gestion=True)
    if not puede:
        return HttpResponseForbidden('Sin permiso.')
    if request.method == 'POST':
        formset = OpcionFormSet(request.POST, instance=pregunta)
        if formset.is_valid():
            formset.save()
            messages.success(request, 'Opciones guardadas.')
            return redirect('gestionar_preguntas', pk=pregunta.cuestionario_id)
    else:
        formset = OpcionFormSet(instance=pregunta)
    return render(request, 'aula_virtual/editar_opciones.html', {
        'pregunta': pregunta, 'curso': curso, 'formset': formset,
    })


@login_required
def publicar_cuestionario(request, pk):
    cuestionario = get_object_or_404(Cuestionario, pk=pk)
    curso, puede = _get_curso_o_403(request, cuestionario.curso_id, solo_gestion=True)
    if not puede:
        return HttpResponseForbidden('Sin permiso.')
    cuestionario.publicado = True
    cuestionario.save()
    _notificar_curso(curso, 'Nuevo cuestionario disponible', f'{curso.nombre}: "{cuestionario.titulo}"')
    messages.success(request, 'Cuestionario publicado a los estudiantes.')
    return redirect('aula_curso', curso_pk=curso.pk)


@login_required
def detalle_cuestionario(request, pk):
    cuestionario = get_object_or_404(Cuestionario, pk=pk)
    curso, permitido = _get_curso_o_403(request, cuestionario.curso_id)
    if not permitido:
        return HttpResponseForbidden('Sin acceso.')
    puede_gestionar = request.user.is_administrador() or curso.docente_id == request.user.id

    mis_intentos = None
    if request.user.is_estudiante():
        mis_intentos = cuestionario.intentos.filter(estudiante=request.user).order_by('-numero_intento')

    return render(request, 'aula_virtual/detalle_cuestionario.html', {
        'cuestionario': cuestionario, 'curso': curso, 'puede_gestionar': puede_gestionar,
        'mis_intentos': mis_intentos,
    })


@login_required
def iniciar_intento(request, pk):
    cuestionario = get_object_or_404(Cuestionario, pk=pk)
    curso, permitido = _get_curso_o_403(request, cuestionario.curso_id)
    if not permitido or not request.user.is_estudiante():
        return HttpResponseForbidden('Sin acceso.')
    if not cuestionario.disponible_ahora():
        messages.error(request, 'Este cuestionario no está disponible en este momento.')
        return redirect('detalle_cuestionario', pk=pk)
    ya_hechos = cuestionario.intentos_de(request.user)
    if ya_hechos >= cuestionario.intentos_permitidos:
        messages.error(request, 'Ya usaste todos tus intentos permitidos.')
        return redirect('detalle_cuestionario', pk=pk)
    intento = IntentoCuestionario.objects.create(
        cuestionario=cuestionario, estudiante=request.user, numero_intento=ya_hechos + 1
    )
    return redirect('resolver_intento', pk=intento.pk)


@login_required
def resolver_intento(request, pk):
    intento = get_object_or_404(IntentoCuestionario, pk=pk)
    if intento.estudiante_id != request.user.id:
        return HttpResponseForbidden('Sin acceso.')
    if intento.fecha_fin:
        return redirect('resultado_intento', pk=pk)

    preguntas = intento.cuestionario.preguntas.prefetch_related('opciones')

    if request.method == 'POST':
        for pregunta in preguntas:
            opcion_id = request.POST.get(f'pregunta_{pregunta.id}')
            RespuestaPregunta.objects.update_or_create(
                intento=intento, pregunta=pregunta,
                defaults={'opcion_seleccionada_id': opcion_id or None}
            )
        intento.finalizar()
        messages.success(request, f'Cuestionario enviado. Nota: {intento.nota}')
        return redirect('resultado_intento', pk=pk)

    return render(request, 'aula_virtual/resolver_intento.html', {'intento': intento, 'preguntas': preguntas})


@login_required
def resultado_intento(request, pk):
    intento = get_object_or_404(IntentoCuestionario, pk=pk)
    if intento.estudiante_id != request.user.id and not (
        request.user.is_administrador() or intento.cuestionario.curso.docente_id == request.user.id
    ):
        return HttpResponseForbidden('Sin acceso.')
    respuestas = intento.respuestas.select_related('pregunta', 'opcion_seleccionada')
    return render(request, 'aula_virtual/resultado_intento.html', {'intento': intento, 'respuestas': respuestas})


# ══════════════════════════════════════════════════════════════════
# 5. CALENDARIO
# ══════════════════════════════════════════════════════════════════

@login_required
def calendario(request):
    agenda = _construir_agenda(request.user)
    return render(request, 'aula_virtual/calendario.html', {'agenda': agenda})


@login_required
def crear_evento(request):
    user = request.user
    if user.is_estudiante():
        cursos_qs = Curso.objects.filter(matriculas__estudiante=user, matriculas__activa=True)
    elif user.is_docente():
        cursos_qs = Curso.objects.filter(docente=user)
    else:
        cursos_qs = Curso.objects.all()

    if request.method == 'POST':
        form = EventoCalendarioForm(request.POST, cursos_qs=cursos_qs)
        if form.is_valid():
            evento = form.save(commit=False)
            evento.creado_por = user
            evento.save()
            messages.success(request, f'Evento "{evento.titulo}" agregado al calendario.')
            return redirect('calendario')
    else:
        form = EventoCalendarioForm(cursos_qs=cursos_qs)
    return render(request, 'aula_virtual/form_simple.html', {'form': form, 'titulo': 'Nuevo evento'})


# ══════════════════════════════════════════════════════════════════
# 6. MENSAJERÍA INTERNA
# ══════════════════════════════════════════════════════════════════

@login_required
def bandeja_mensajes(request):
    conversaciones = request.user.conversaciones.prefetch_related('participantes', 'mensajes')
    data = [{
        'conv': c, 'otros': c.participantes.exclude(id=request.user.id), 'ultimo': c.ultimo_mensaje(),
        'no_leidos': c.no_leidos_para(request.user),
    } for c in conversaciones]
    data.sort(key=lambda d: d['ultimo'].fecha_envio if d['ultimo'] else timezone.now(), reverse=True)
    return render(request, 'aula_virtual/bandeja_mensajes.html', {'conversaciones': data})


@login_required
def nueva_conversacion(request):
    destinatarios = Usuario.objects.exclude(id=request.user.id).order_by('first_name')
    if request.method == 'POST':
        destinatario_id = request.POST.get('destinatario')
        contenido = request.POST.get('contenido', '').strip()
        destinatario = get_object_or_404(Usuario, pk=destinatario_id)
        if not contenido:
            messages.error(request, 'Escribe un mensaje.')
        else:
            conv = Conversacion.objects.filter(participantes=request.user).filter(participantes=destinatario).first()
            if not conv:
                conv = Conversacion.objects.create()
                conv.participantes.add(request.user, destinatario)
            MensajePrivado.objects.create(conversacion=conv, remitente=request.user, contenido=contenido)
            conv.marcar_leida(request.user)
            Notificacion.objects.create(
                usuario=destinatario, titulo='Nuevo mensaje',
                mensaje=f'{request.user.get_full_name()} te escribió.', tipo_id='info'
            )
            return redirect('ver_conversacion', pk=conv.pk)
    return render(request, 'aula_virtual/nueva_conversacion.html', {'destinatarios': destinatarios})


@login_required
def ver_conversacion(request, pk):
    conv = get_object_or_404(Conversacion, pk=pk)
    if request.user not in conv.participantes.all():
        return HttpResponseForbidden('Sin acceso.')
    if request.method == 'POST':
        form = MensajePrivadoForm(request.POST)
        if form.is_valid():
            mensaje = form.save(commit=False)
            mensaje.conversacion = conv
            mensaje.remitente = request.user
            mensaje.save()
            conv.marcar_leida(request.user)
            for p in conv.participantes.exclude(id=request.user.id):
                Notificacion.objects.create(
                    usuario=p, titulo='Nuevo mensaje',
                    mensaje=f'{request.user.get_full_name()} te escribió.', tipo_id='info'
                )
            return redirect('ver_conversacion', pk=pk)
    else:
        form = MensajePrivadoForm()
    conv.marcar_leida(request.user)
    mensajes = conv.mensajes.select_related('remitente')
    return render(request, 'aula_virtual/ver_conversacion.html', {'conv': conv, 'mensajes': mensajes, 'form': form})


# ══════════════════════════════════════════════════════════════════
# 7. ASISTENCIA
# ══════════════════════════════════════════════════════════════════

@login_required
def lista_asistencia(request, curso_pk):
    curso, puede = _get_curso_o_403(request, curso_pk, solo_gestion=True)
    if not puede:
        messages.error(request, 'Sin permiso para gestionar asistencia de este curso.')
        return redirect('aula_curso', curso_pk=curso.pk)
    sesiones = curso.sesiones_asistencia.all()
    return render(request, 'aula_virtual/lista_asistencia.html', {'curso': curso, 'sesiones': sesiones})


@login_required
def crear_sesion_asistencia(request, curso_pk):
    curso, puede = _get_curso_o_403(request, curso_pk, solo_gestion=True)
    if not puede:
        return HttpResponseForbidden('Sin permiso.')
    if request.method == 'POST':
        form = SesionAsistenciaForm(request.POST, curso=curso)
        if form.is_valid():
            sesion = form.save(commit=False)
            sesion.curso = curso
            sesion.creado_por = request.user
            sesion.save()
            for m in Matricula.objects.filter(curso=curso, activa=True).select_related('estudiante'):
                RegistroAsistencia.objects.get_or_create(sesion=sesion, estudiante=m.estudiante)
            messages.success(request, 'Sesión de asistencia creada.')
            return redirect('tomar_asistencia', pk=sesion.pk)
    else:
        form = SesionAsistenciaForm(curso=curso)
    return render(request, 'aula_virtual/form_simple.html', {'form': form, 'titulo': 'Nueva sesión de asistencia', 'curso': curso})


@login_required
def tomar_asistencia(request, pk):
    sesion = get_object_or_404(SesionAsistencia, pk=pk)
    curso, puede = _get_curso_o_403(request, sesion.curso_id, solo_gestion=True)
    if not puede:
        return HttpResponseForbidden('Sin permiso.')
    if request.method == 'POST':
        formset = RegistroAsistenciaFormSet(request.POST, instance=sesion)
        if formset.is_valid():
            formset.save()
            messages.success(request, 'Asistencia guardada.')
            return redirect('lista_asistencia', curso_pk=curso.pk)
    else:
        formset = RegistroAsistenciaFormSet(instance=sesion)
    return render(request, 'aula_virtual/tomar_asistencia.html', {'sesion': sesion, 'curso': curso, 'formset': formset})


@login_required
def mi_asistencia(request, curso_pk):
    curso, permitido = _get_curso_o_403(request, curso_pk)
    if not permitido or not request.user.is_estudiante():
        return HttpResponseForbidden('Sin acceso.')
    registros = RegistroAsistencia.objects.filter(
        sesion__curso=curso, estudiante=request.user
    ).select_related('sesion', 'estado').order_by('-sesion__fecha')
    return render(request, 'aula_virtual/mi_asistencia.html', {'curso': curso, 'registros': registros})


# ══════════════════════════════════════════════════════════════════
# 8. GLOSARIO DEL CURSO
# ══════════════════════════════════════════════════════════════════

@login_required
def lista_glosario(request, curso_pk):
    curso, permitido = _get_curso_o_403(request, curso_pk)
    if not permitido:
        return HttpResponseForbidden('Sin acceso.')
    puede_gestionar = request.user.is_administrador() or curso.docente_id == request.user.id
    q = request.GET.get('q', '').strip()
    terminos = curso.terminos_glosario.all()
    if q:
        terminos = terminos.filter(termino__icontains=q)
    return render(request, 'aula_virtual/lista_glosario.html', {
        'curso': curso, 'terminos': terminos, 'puede_gestionar': puede_gestionar, 'q': q,
    })


@login_required
def crear_termino_glosario(request, curso_pk):
    curso, permitido = _get_curso_o_403(request, curso_pk)
    if not permitido:
        return HttpResponseForbidden('Sin acceso.')
    if request.method == 'POST':
        form = TerminoGlosarioForm(request.POST)
        if form.is_valid():
            termino = form.save(commit=False)
            termino.curso = curso
            termino.creado_por = request.user
            termino.save()
            messages.success(request, f'Término "{termino.termino}" agregado al glosario.')
            return redirect('lista_glosario', curso_pk=curso.pk)
    else:
        form = TerminoGlosarioForm()
    return render(request, 'aula_virtual/form_simple.html', {'form': form, 'titulo': 'Nuevo término', 'curso': curso})


# ══════════════════════════════════════════════════════════════════
# 9. RÚBRICAS
# ══════════════════════════════════════════════════════════════════

@login_required
def lista_rubricas(request, curso_pk):
    curso, puede = _get_curso_o_403(request, curso_pk, solo_gestion=True)
    if not puede:
        return HttpResponseForbidden('Sin permiso.')
    rubricas = curso.rubricas.prefetch_related('criterios')
    return render(request, 'aula_virtual/lista_rubricas.html', {'curso': curso, 'rubricas': rubricas})


@login_required
def crear_rubrica(request, curso_pk):
    curso, puede = _get_curso_o_403(request, curso_pk, solo_gestion=True)
    if not puede:
        return HttpResponseForbidden('Sin permiso.')
    if request.method == 'POST':
        form = RubricaForm(request.POST)
        if form.is_valid():
            rubrica = form.save(commit=False)
            rubrica.curso = curso
            rubrica.creado_por = request.user
            rubrica.save()
            messages.success(request, f'Rúbrica "{rubrica.nombre}" creada. Ahora agrega sus criterios.')
            return redirect('editar_criterios_rubrica', pk=rubrica.pk)
    else:
        form = RubricaForm()
    return render(request, 'aula_virtual/form_simple.html', {'form': form, 'titulo': 'Nueva rúbrica', 'curso': curso})


@login_required
def editar_criterios_rubrica(request, pk):
    rubrica = get_object_or_404(Rubrica, pk=pk)
    curso, puede = _get_curso_o_403(request, rubrica.curso_id, solo_gestion=True)
    if not puede:
        return HttpResponseForbidden('Sin permiso.')
    if request.method == 'POST':
        formset = CriterioFormSet(request.POST, instance=rubrica)
        if formset.is_valid():
            formset.save()
            messages.success(request, 'Criterios guardados.')
            return redirect('lista_rubricas', curso_pk=curso.pk)
    else:
        formset = CriterioFormSet(instance=rubrica)
    return render(request, 'aula_virtual/editar_criterios_rubrica.html', {
        'rubrica': rubrica, 'curso': curso, 'formset': formset,
    })


# ══════════════════════════════════════════════════════════════════
# 10. TALLERES (evaluación por pares)
# ══════════════════════════════════════════════════════════════════

@login_required
def crear_taller(request, curso_pk):
    curso, puede = _get_curso_o_403(request, curso_pk, solo_gestion=True)
    if not puede:
        return HttpResponseForbidden('Sin permiso.')
    if not curso.rubricas.exists():
        messages.error(request, 'Primero crea una rúbrica para este curso (los talleres se califican con rúbrica).')
        return redirect('crear_rubrica', curso_pk=curso.pk)
    if request.method == 'POST':
        form = TallerForm(request.POST, curso=curso)
        if form.is_valid():
            taller = form.save(commit=False)
            taller.curso = curso
            taller.creado_por = request.user
            taller.save()
            _notificar_curso(curso, 'Nuevo taller (evaluación por pares)', f'{curso.nombre}: "{taller.titulo}"')
            messages.success(request, f'Taller "{taller.titulo}" creado.')
            return redirect('detalle_taller', pk=taller.pk)
    else:
        form = TallerForm(curso=curso)
    return render(request, 'aula_virtual/form_simple.html', {'form': form, 'titulo': 'Nuevo taller', 'curso': curso})


@login_required
def detalle_taller(request, pk):
    taller = get_object_or_404(Taller, pk=pk)
    curso, permitido = _get_curso_o_403(request, taller.curso_id)
    if not permitido:
        return HttpResponseForbidden('Sin acceso.')
    puede_gestionar = request.user.is_administrador() or curso.docente_id == request.user.id

    mi_entrega, form_entrega, mis_asignaciones = None, None, None
    if request.user.is_estudiante():
        mi_entrega = EntregaTaller.objects.filter(taller=taller, estudiante=request.user).first()
        if taller.fase_entrega_abierta():
            if request.method == 'POST' and 'entregar' in request.POST:
                form_entrega = EntregaTallerForm(request.POST, request.FILES, instance=mi_entrega)
                if form_entrega.is_valid():
                    entrega = form_entrega.save(commit=False)
                    entrega.taller = taller
                    entrega.estudiante = request.user
                    entrega.save()
                    messages.success(request, 'Entrega del taller guardada.')
                    return redirect('detalle_taller', pk=pk)
            else:
                form_entrega = EntregaTallerForm(instance=mi_entrega)
        mis_asignaciones = AsignacionRevision.objects.filter(
            taller=taller, revisor=request.user
        ).select_related('entrega__estudiante')

    entregas = None
    if puede_gestionar:
        entregas = taller.entregas.select_related('estudiante')

    return render(request, 'aula_virtual/detalle_taller.html', {
        'taller': taller, 'curso': curso, 'puede_gestionar': puede_gestionar,
        'mi_entrega': mi_entrega, 'form_entrega': form_entrega,
        'mis_asignaciones': mis_asignaciones, 'entregas': entregas,
    })


@login_required
def asignar_revisiones(request, pk):
    taller = get_object_or_404(Taller, pk=pk)
    curso, puede = _get_curso_o_403(request, taller.curso_id, solo_gestion=True)
    if not puede:
        return HttpResponseForbidden('Sin permiso.')
    entregas = list(taller.entregas.all())
    if len(entregas) < 2:
        messages.error(request, 'Se necesitan al menos 2 entregas para asignar revisiones cruzadas.')
        return redirect('detalle_taller', pk=pk)

    n = taller.revisiones_por_estudiante
    asignaciones_creadas = 0
    for entrega in entregas:
        posibles = [e for e in entregas if e.estudiante_id != entrega.estudiante_id]
        random.shuffle(posibles)
        for otra in posibles[:n]:
            _, creada = AsignacionRevision.objects.get_or_create(
                taller=taller, revisor=entrega.estudiante, entrega=otra
            )
            if creada:
                asignaciones_creadas += 1
                Notificacion.objects.create(
                    usuario=entrega.estudiante, titulo='Tienes revisiones de taller pendientes',
                    mensaje=f'"{taller.titulo}": revisa el trabajo de un compañero.', tipo_id='info'
                )
    messages.success(request, f'{asignaciones_creadas} asignaciones de revisión creadas.')
    return redirect('detalle_taller', pk=pk)


@login_required
def revisar_par(request, asignacion_pk):
    asignacion = get_object_or_404(AsignacionRevision, pk=asignacion_pk)
    if asignacion.revisor_id != request.user.id:
        return HttpResponseForbidden('Sin acceso.')
    taller = asignacion.taller
    criterios = taller.rubrica.criterios.all()
    revision, _ = RevisionPar.objects.get_or_create(asignacion=asignacion)

    if request.method == 'POST':
        form = RevisionParForm(request.POST, criterios=criterios)
        if form.is_valid():
            for criterio in criterios:
                puntos = form.puntos_por_criterio()[criterio.id]
                CalificacionCriterioTaller.objects.update_or_create(
                    revision=revision, criterio=criterio, defaults={'puntos_obtenidos': puntos}
                )
            revision.comentario_general = form.cleaned_data['comentario_general']
            revision.completada = True
            revision.save()
            messages.success(request, 'Revisión enviada. ¡Gracias por retroalimentar a tu compañero!')
            return redirect('detalle_taller', pk=taller.pk)
    else:
        form = RevisionParForm(criterios=criterios)

    return render(request, 'aula_virtual/revisar_par.html', {
        'asignacion': asignacion, 'taller': taller, 'form': form,
    })


# ══════════════════════════════════════════════════════════════════
# 11. GRUPOS DEL CURSO
# ══════════════════════════════════════════════════════════════════

@login_required
def lista_grupos_curso(request, curso_pk):
    curso, puede = _get_curso_o_403(request, curso_pk, solo_gestion=True)
    if not puede:
        return HttpResponseForbidden('Sin permiso.')
    grupos = curso.grupos_curso.prefetch_related('miembros__estudiante')
    matriculados = Usuario.objects.filter(matriculas__curso=curso, matriculas__activa=True)
    return render(request, 'aula_virtual/lista_grupos_curso.html', {
        'curso': curso, 'grupos': grupos, 'matriculados': matriculados,
    })


@login_required
def crear_grupo_curso(request, curso_pk):
    curso, puede = _get_curso_o_403(request, curso_pk, solo_gestion=True)
    if not puede:
        return HttpResponseForbidden('Sin permiso.')
    if request.method == 'POST':
        form = GrupoCursoForm(request.POST)
        if form.is_valid():
            grupo = form.save(commit=False)
            grupo.curso = curso
            grupo.creado_por = request.user
            grupo.save()
            messages.success(request, f'Grupo "{grupo.nombre}" creado.')
            return redirect('lista_grupos_curso', curso_pk=curso.pk)
    else:
        form = GrupoCursoForm()
    return render(request, 'aula_virtual/form_simple.html', {'form': form, 'titulo': 'Nuevo grupo', 'curso': curso})


@login_required
def actualizar_miembros_grupo(request, grupo_pk):
    grupo = get_object_or_404(GrupoCurso, pk=grupo_pk)
    curso, puede = _get_curso_o_403(request, grupo.curso_id, solo_gestion=True)
    if not puede:
        return HttpResponseForbidden('Sin permiso.')
    if request.method == 'POST':
        ids = request.POST.getlist('estudiantes')
        MiembroGrupoCurso.objects.filter(grupo=grupo).delete()
        for uid in ids:
            MiembroGrupoCurso.objects.get_or_create(grupo=grupo, estudiante_id=uid)
        messages.success(request, f'Miembros de "{grupo.nombre}" actualizados.')
    return redirect('lista_grupos_curso', curso_pk=curso.pk)


# ══════════════════════════════════════════════════════════════════
# 12. RESTRICCIONES DE ACCESO CONDICIONADAS
# ══════════════════════════════════════════════════════════════════

@login_required
def agregar_requisito(request, modelo, pk):
    ModelClass = _MODELOS_CON_REQUISITO.get(modelo)
    if not ModelClass:
        return HttpResponseForbidden('Tipo de contenido inválido.')
    objeto = get_object_or_404(ModelClass, pk=pk)
    curso_id = objeto.curso_id if hasattr(objeto, 'curso_id') else objeto.tema.curso_id
    curso, puede = _get_curso_o_403(request, curso_id, solo_gestion=True)
    if not puede:
        return HttpResponseForbidden('Sin permiso.')
    if request.method == 'POST':
        form = RequisitoAccesoForm(request.POST, curso=curso)
        if form.is_valid():
            requisito = form.save(commit=False)
            requisito.content_type = ContentType.objects.get_for_model(ModelClass)
            requisito.object_id = objeto.pk
            requisito.save()
            messages.success(request, f'Requisito de acceso agregado a "{objeto}".')
            return redirect('aula_curso', curso_pk=curso.pk)
    else:
        form = RequisitoAccesoForm(curso=curso)
    return render(request, 'aula_virtual/form_simple.html', {
        'form': form, 'titulo': f'Requisito de acceso — {objeto}', 'curso': curso,
    })


# ══════════════════════════════════════════════════════════════════
# 13. VIDEOCONFERENCIA INTEGRADA
# ══════════════════════════════════════════════════════════════════

@login_required
def crear_sesion_virtual(request, curso_pk):
    curso, puede = _get_curso_o_403(request, curso_pk, solo_gestion=True)
    if not puede:
        return HttpResponseForbidden('Sin permiso.')
    if request.method == 'POST':
        form = SesionVirtualForm(request.POST, curso=curso)
        if form.is_valid():
            sesion = form.save(commit=False)
            sesion.curso = curso
            sesion.creado_por = request.user
            sesion.save()
            _notificar_curso(
                curso, 'Nueva sesión virtual programada',
                f'{curso.nombre}: "{sesion.titulo}" — {sesion.fecha_hora:%d/%m/%Y %H:%M} ({sesion.get_plataforma_display()})'
            )
            messages.success(request, f'Sesión "{sesion.titulo}" programada.')
            return redirect('aula_curso', curso_pk=curso.pk)
    else:
        form = SesionVirtualForm(curso=curso)
    return render(request, 'aula_virtual/form_simple.html', {'form': form, 'titulo': 'Nueva sesión virtual', 'curso': curso})


# ══════════════════════════════════════════════════════════════════
# 14. COPIA DE SEGURIDAD / DUPLICAR CURSO
# ══════════════════════════════════════════════════════════════════

@login_required
def duplicar_curso(request, curso_pk):
    """Clona la ESTRUCTURA de contenido de un curso (temas, recursos,
    tareas, cuestionarios+preguntas+opciones, foros vacíos, glosario y
    rúbricas) hacia un nuevo Curso en otro período. No copia datos de
    estudiantes (entregas, mensajes de foro, asistencia, intentos):
    igual que el 'backup y restore' de Moodle usado para reutilizar un
    curso de un semestre a otro."""
    curso_origen = get_object_or_404(Curso, pk=curso_pk)
    if not (request.user.is_administrador() or curso_origen.docente_id == request.user.id):
        return HttpResponseForbidden('Sin permiso.')

    from cursos.models import PeriodoAcademico
    if request.method == 'POST':
        periodo_id = request.POST.get('periodo')
        nuevo_codigo = request.POST.get('codigo', '').strip() or f"{curso_origen.codigo}-COPIA"
        periodo = get_object_or_404(PeriodoAcademico, pk=periodo_id)

        nuevo = Curso.objects.create(
            codigo=nuevo_codigo, nombre=curso_origen.nombre, descripcion=curso_origen.descripcion,
            creditos=curso_origen.creditos, docente=curso_origen.docente, periodo=periodo,
            asignatura=curso_origen.asignatura, grupo=curso_origen.grupo,
            horario=curso_origen.horario, cupo_maximo=curso_origen.cupo_maximo, activo=True,
        )

        mapa_temas = {}
        for tema in curso_origen.temas.all():
            nuevo_tema = Tema.objects.create(
                curso=nuevo, titulo=tema.titulo, descripcion=tema.descripcion, orden=tema.orden
            )
            mapa_temas[tema.id] = nuevo_tema
            for recurso in tema.recursos.all():
                Recurso.objects.create(
                    tema=nuevo_tema, titulo=recurso.titulo, descripcion=recurso.descripcion,
                    tipo=recurso.tipo, archivo=recurso.archivo, url_externa=recurso.url_externa,
                    contenido_html=recurso.contenido_html, orden=recurso.orden, publicado_por=request.user,
                )

        for tarea in curso_origen.tareas.all():
            Tarea.objects.create(
                curso=nuevo, tema=mapa_temas.get(tarea.tema_id), titulo=tarea.titulo,
                instrucciones=tarea.instrucciones, archivo_adjunto=tarea.archivo_adjunto,
                puntos_maximos=tarea.puntos_maximos, fecha_entrega=tarea.fecha_entrega,
                permite_entrega_tardia=tarea.permite_entrega_tardia, creado_por=request.user,
            )

        for cuestionario in curso_origen.cuestionarios.all():
            nuevo_c = Cuestionario.objects.create(
                curso=nuevo, tema=mapa_temas.get(cuestionario.tema_id), titulo=cuestionario.titulo,
                descripcion=cuestionario.descripcion, tiempo_limite_minutos=cuestionario.tiempo_limite_minutos,
                intentos_permitidos=cuestionario.intentos_permitidos, publicado=False, creado_por=request.user,
            )
            for pregunta in cuestionario.preguntas.all():
                nueva_p = Pregunta.objects.create(
                    cuestionario=nuevo_c, texto=pregunta.texto, tipo=pregunta.tipo,
                    puntos=pregunta.puntos, orden=pregunta.orden,
                )
                for opcion in pregunta.opciones.all():
                    OpcionPregunta.objects.create(
                        pregunta=nueva_p, texto=opcion.texto, es_correcta=opcion.es_correcta, orden=opcion.orden
                    )

        for foro in curso_origen.foros.all():
            Foro.objects.create(curso=nuevo, titulo=foro.titulo, descripcion=foro.descripcion, creado_por=request.user)

        for termino in curso_origen.terminos_glosario.all():
            TerminoGlosario.objects.create(
                curso=nuevo, termino=termino.termino, definicion=termino.definicion, creado_por=request.user
            )

        for rubrica in curso_origen.rubricas.all():
            nueva_r = Rubrica.objects.create(curso=nuevo, nombre=rubrica.nombre, creado_por=request.user)
            for criterio in rubrica.criterios.all():
                CriterioRubrica.objects.create(
                    rubrica=nueva_r, nombre=criterio.nombre, descripcion=criterio.descripcion,
                    puntos_maximos=criterio.puntos_maximos, orden=criterio.orden,
                )

        messages.success(
            request,
            f'Curso duplicado como "{nuevo.codigo}" en {periodo.nombre}. '
            f'Revisa y ajusta las fechas de entrega antes de publicarlo.'
        )
        return redirect('detalle_curso', pk=nuevo.pk)

    periodos = PeriodoAcademico.objects.all().order_by('-fecha_inicio')
    return render(request, 'aula_virtual/duplicar_curso.html', {'curso': curso_origen, 'periodos': periodos})


# ══════════════════════════════════════════════════════════════════
# 15. EXPORTAR CALENDARIO (iCal)
# ══════════════════════════════════════════════════════════════════

def _construir_agenda(user):
    if user.is_estudiante():
        curso_ids = list(Matricula.objects.filter(estudiante=user, activa=True).values_list('curso_id', flat=True))
    elif user.is_docente():
        curso_ids = list(Curso.objects.filter(docente=user).values_list('id', flat=True))
    else:
        curso_ids = list(Curso.objects.values_list('id', flat=True))

    eventos = list(EventoCalendario.objects.filter(
        Q(creado_por=user) | Q(curso_id__in=curso_ids)
    ).select_related('tipo', 'curso'))
    tareas = Tarea.objects.filter(curso_id__in=curso_ids).select_related('curso')
    cuestionarios = Cuestionario.objects.filter(curso_id__in=curso_ids, publicado=True).select_related('curso')
    sesiones_virtuales = SesionVirtual.objects.filter(curso_id__in=curso_ids).select_related('curso', 'plataforma')

    agenda = []
    for e in eventos:
        agenda.append({
            'titulo': e.titulo, 'fecha': e.fecha_inicio, 'tipo': e.get_tipo_display(),
            'curso': e.curso, 'color': e.tipo.color if e.tipo_id else '#3b82f6', 'origen': 'evento',
        })
    for t in tareas:
        agenda.append({
            'titulo': f'Entrega: {t.titulo}', 'fecha': t.fecha_entrega, 'tipo': 'Tarea',
            'curso': t.curso, 'color': '#f59e0b', 'origen': 'tarea', 'url_id': t.id,
        })
    for c in cuestionarios:
        if c.fecha_fin:
            agenda.append({
                'titulo': f'Cierra: {c.titulo}', 'fecha': c.fecha_fin, 'tipo': 'Cuestionario',
                'curso': c.curso, 'color': '#8b5cf6', 'origen': 'cuestionario', 'url_id': c.id,
            })
    for s in sesiones_virtuales:
        agenda.append({
            'titulo': f'Videollamada: {s.titulo}', 'fecha': s.fecha_hora, 'tipo': s.get_plataforma_display(),
            'curso': s.curso, 'color': '#0ea5e9', 'origen': 'video', 'url_extra': s.url_reunion,
        })
    agenda.sort(key=lambda x: x['fecha'])
    return agenda


@login_required
def calendario_ics(request):
    """Exporta la agenda del usuario en formato iCalendar (.ics),
    importable directamente en Google Calendar, Outlook o Apple Calendar."""
    agenda = _construir_agenda(request.user)
    lineas = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//NexoAcademico//AulaVirtual//ES']
    for item in agenda:
        dt = item['fecha'].strftime('%Y%m%dT%H%M%S')
        uid = f"{item['origen']}-{item['titulo']}-{dt}@nexoacademico"
        resumen = item['titulo'].replace(',', '\\,')
        descripcion = (item['curso'].nombre if item['curso'] else '').replace(',', '\\,')
        lineas += [
            'BEGIN:VEVENT',
            f'UID:{uid}',
            f'DTSTAMP:{timezone.now().strftime("%Y%m%dT%H%M%SZ")}',
            f'DTSTART:{dt}',
            f'SUMMARY:{resumen}',
            f'DESCRIPTION:{descripcion}',
            'END:VEVENT',
        ]
    lineas.append('END:VCALENDAR')
    respuesta = HttpResponse('\r\n'.join(lineas), content_type='text/calendar; charset=utf-8')
    respuesta['Content-Disposition'] = 'attachment; filename="calendario_aula_virtual.ics"'
    return respuesta
