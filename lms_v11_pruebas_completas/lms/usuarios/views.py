from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Count
from .models import Usuario
from .forms import RegistroUsuarioForm, LoginForm, EditarPerfilForm
from cursos.models import Curso, Matricula
from evaluaciones.models import Calificacion
from notificaciones.models import Notificacion


def registro(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        # Inyectamos el rol del radio button personalizado al POST mutable
        data = request.POST.copy()
        rol = data.get('rol', 'estudiante')
        if rol not in ['estudiante', 'docente', 'administrador']:
            rol = 'estudiante'
        data['rol'] = rol
        form = RegistroUsuarioForm(data)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'¡Bienvenido, {user.get_full_name()}! Tu cuenta ha sido creada.')
            return redirect('dashboard')
    else:
        form = RegistroUsuarioForm()
    return render(request, 'usuarios/registro.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'¡Bienvenido de vuelta, {user.get_full_name()}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos.')
    else:
        form = LoginForm()
    return render(request, 'usuarios/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, 'Has cerrado sesión correctamente.')
    return redirect('home')


@login_required
def perfil(request):
    if request.method == 'POST':
        form = EditarPerfilForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil actualizado correctamente.')
            return redirect('perfil')
    else:
        form = EditarPerfilForm(instance=request.user)

    context = {'form': form}
    user = request.user

    if user.is_estudiante():
        matriculas = Matricula.objects.filter(estudiante=user, activa=True).select_related(
            'curso__docente', 'curso__asignatura'
        )
        promedio = Calificacion.objects.filter(estudiante=user).aggregate(p=Avg('nota'))['p']
        context.update({
            'matriculas': matriculas,
            'total_cursos': matriculas.count(),
            'promedio_general': round(promedio, 2) if promedio else 0,
        })
        return render(request, 'usuarios/perfil_estudiante.html', context)

    if user.is_docente():
        cursos = Curso.objects.filter(docente=user).select_related('asignatura', 'grupo')
        context.update({
            'cursos': cursos,
            'total_cursos': cursos.count(),
            'total_estudiantes': Matricula.objects.filter(
                curso__in=cursos, activa=True
            ).values('estudiante').distinct().count(),
        })
        return render(request, 'usuarios/perfil_docente.html', context)

    if user.is_administrador():
        context.update({
            'total_estudiantes': Usuario.objects.filter(rol='estudiante').count(),
            'total_docentes': Usuario.objects.filter(rol='docente').count(),
            'total_cursos': Curso.objects.filter(activo=True).count(),
        })
        return render(request, 'usuarios/perfil_administrador.html', context)

    return render(request, 'usuarios/perfil.html', context)


@login_required
def lista_usuarios(request):
    if not request.user.is_administrador():
        messages.error(request, 'No tienes permiso para ver esta página.')
        return redirect('dashboard')
    rol_filtro = request.GET.get('rol', '')
    usuarios = Usuario.objects.all().order_by('rol', 'last_name')
    if rol_filtro in ['estudiante', 'docente', 'administrador']:
        usuarios = usuarios.filter(rol=rol_filtro)
    return render(request, 'usuarios/lista_usuarios.html', {'usuarios': usuarios})


@login_required
def crear_usuario_admin(request):
    """El admin crea usuarios con cualquier rol."""
    if not request.user.is_administrador():
        messages.error(request, 'Solo el administrador puede crear usuarios.')
        return redirect('lista_usuarios')
    if request.method == 'POST':
        form = RegistroUsuarioForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Usuario {user.get_full_name()} ({user.get_rol_display()}) creado correctamente.')
            return redirect('lista_usuarios')
    else:
        form = RegistroUsuarioForm()
    return render(request, 'usuarios/crear_usuario_admin.html', {'form': form})


@login_required
def detalle_docente(request, pk):
    """Admin ve el perfil completo del docente y sus asignaciones."""
    if not request.user.is_administrador():
        messages.error(request, 'Sin permiso.')
        return redirect('dashboard')
    from cursos.models import Curso
    from evaluaciones.models import Evaluacion, Calificacion
    from academico.models import Grupo, Asignatura
    from cursos.models import PeriodoAcademico

    docente = get_object_or_404(Usuario, pk=pk, rol='docente')
    cursos  = Curso.objects.filter(docente=docente).select_related(
        'grupo','asignatura','periodo','asignatura__carrera'
    )
    return render(request, 'usuarios/detalle_docente.html', {
        'docente': docente,
        'cursos': cursos,
    })


@login_required
def asignar_docente(request, docente_pk):
    """Admin asigna un curso (con grupo, asignatura, carrera, turno, periodo) al docente."""
    if not request.user.is_administrador():
        messages.error(request, 'Sin permiso.')
        return redirect('lista_usuarios')

    docente = get_object_or_404(Usuario, pk=docente_pk, rol='docente')
    from cursos.models import Curso, PeriodoAcademico
    from academico.models import Grupo, Asignatura, Carrera, Anio

    if request.method == 'POST':
        curso_id = request.POST.get('curso_id')
        if curso_id:
            curso = get_object_or_404(Curso, pk=curso_id)
            curso.docente = docente
            # Actualizar campos extra si se envían
            grupo_id   = request.POST.get('grupo_id')
            asig_id    = request.POST.get('asignatura_id')
            periodo_id = request.POST.get('periodo_id')
            if grupo_id:   curso.grupo      = get_object_or_404(Grupo, pk=grupo_id)
            if asig_id:    curso.asignatura = get_object_or_404(Asignatura, pk=asig_id)
            if periodo_id: curso.periodo    = get_object_or_404(PeriodoAcademico, pk=periodo_id)
            curso.save()
            messages.success(request, f'Curso "{curso.nombre}" asignado a {docente.get_full_name()}.')
            return redirect('detalle_docente', pk=docente_pk)

    cursos_sin_docente = Curso.objects.filter(docente__isnull=True, activo=True).select_related('grupo','asignatura','periodo')
    cursos_del_docente = Curso.objects.filter(docente=docente).select_related('grupo','asignatura','periodo')
    grupos   = Grupo.objects.filter(activo=True).select_related('carrera','anio')
    asigs    = Asignatura.objects.select_related('carrera','anio').all()
    periodos = PeriodoAcademico.objects.all().order_by('-fecha_inicio')

    return render(request, 'usuarios/asignar_docente.html', {
        'docente': docente,
        'cursos_sin_docente': cursos_sin_docente,
        'cursos_del_docente': cursos_del_docente,
        'grupos': grupos,
        'asignaturas': asigs,
        'periodos': periodos,
    })


@login_required
def quitar_curso_docente(request, docente_pk, curso_pk):
    """Admin quita un curso asignado al docente."""
    if not request.user.is_administrador():
        return redirect('lista_usuarios')
    from cursos.models import Curso
    curso = get_object_or_404(Curso, pk=curso_pk, docente__pk=docente_pk)
    curso.docente = None
    curso.save()
    messages.success(request, f'Curso "{curso.nombre}" desasignado.')
    return redirect('detalle_docente', pk=docente_pk)
