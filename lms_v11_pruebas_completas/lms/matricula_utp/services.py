"""
Reglas de negocio del comportamiento real de matrícula tipo UTP:
- cita de matrícula individual por estudiante
- armado de horario tipo "carrito" con verificación de choques
- recargo por matrícula tardía (50% días 1-7, 100% días 8-15)
- validación de prerrequisitos antes de confirmar

Se implementan como funciones simples (no requieren tablas nuevas más allá
de las ya definidas en models.py) para poder reutilizarlas desde las vistas
y, si se quiere, desde comandos de administración o señales.
"""
from datetime import timedelta
from decimal import Decimal

from django.utils import timezone

from cursos.models import Matricula, EstadoMatricula


ESTADOS_QUE_OCUPAN_CUPO = ('carrito', 'confirmada')


def calcular_recargo(periodo, fecha=None):
    """Devuelve el porcentaje de recargo por mora (Decimal 0, 50 o 100)
    según cuántos días han pasado desde periodo.fecha_fin_matricula.

    Reglas (comportamiento real UTP):
      - Dentro de la ventana (o sin ventana definida): 0%
      - 1..dias_recargo_50 días después del fin de matrícula: 50%
      - dias_recargo_50+1..dias_recargo_100 días después: 100%
      - Más de dias_recargo_100 días después: matrícula tardía ya no permitida
        (se devuelve None para que la vista lo bloquee explícitamente)
    """
    fecha = fecha or timezone.localdate()
    if not periodo.fecha_fin_matricula:
        return Decimal('0')

    dias_tarde = (fecha - periodo.fecha_fin_matricula).days
    if dias_tarde <= 0:
        return Decimal('0')
    if dias_tarde <= periodo.dias_recargo_50:
        return Decimal('50')
    if dias_tarde <= periodo.dias_recargo_100:
        return Decimal('100')
    return None  # fuera de plazo: no se permite matricular por mora


def en_ventana_de_cita_o_general(estudiante, periodo, momento=None):
    """True si el estudiante puede matricular ahora mismo: o bien ya llegó
    su cita individual, o bien ya se abrió la matrícula general para todos
    (fecha_inicio_matricula), lo que ocurra primero."""
    momento = momento or timezone.now()
    cita = getattr(estudiante, 'citas_matricula', None)
    if cita is not None:
        cita_periodo = cita.filter(periodo=periodo).first()
        if cita_periodo and cita_periodo.vigente_en(momento):
            return True
    if periodo.fecha_inicio_matricula:
        return momento.date() >= periodo.fecha_inicio_matricula
    return True


def hay_choque_horario(estudiante, curso_nuevo):
    """Revisa si curso_nuevo choca en día/hora con algún curso que el
    estudiante ya tiene en el carrito o confirmado (excluye retiradas)."""
    horarios_nuevos = list(curso_nuevo.horarios.all())
    if not horarios_nuevos:
        return None

    matriculas_activas = Matricula.objects.filter(
        estudiante=estudiante, estado_id__in=ESTADOS_QUE_OCUPAN_CUPO
    ).exclude(curso=curso_nuevo).select_related('curso')

    for matricula in matriculas_activas:
        for h_existente in matricula.curso.horarios.all():
            for h_nuevo in horarios_nuevos:
                if h_existente.dia_id != h_nuevo.dia_id:
                    continue
                si_choca = (
                    h_nuevo.hora_inicio < h_existente.hora_fin and
                    h_existente.hora_inicio < h_nuevo.hora_fin
                )
                if si_choca:
                    return matricula.curso
    return None


def validar_prerrequisitos(estudiante, curso):
    """Devuelve lista de asignaturas prerrequisito que el estudiante NO ha
    aprobado todavía (lista vacía = puede matricular)."""
    if not curso.asignatura_id:
        return []
    faltantes = []
    for prereq in curso.asignatura.prerequisitos.all():
        aprobado = Matricula.objects.filter(
            estudiante=estudiante,
            curso__asignatura=prereq,
        ).filter(
            curso__evaluaciones__calificaciones__estudiante=estudiante,
            curso__evaluaciones__calificaciones__nota__gte=60,
        ).exists()
        if not aprobado:
            faltantes.append(prereq)
    return faltantes


def generar_citas_matricula(periodo, minutos_por_cita=20):
    """Genera automáticamente una CitaMatricula por estudiante para el
    período dado. La prioridad (y por tanto qué tan temprana es la cita)
    se calcula por créditos aprobados: quien tiene más créditos aprobados
    (más avanzado en la carrera) recibe una cita más temprana, imitando el
    criterio real de la UTP de citar primero a los estudiantes de años
    superiores."""
    from django.db.models import Sum
    from usuarios.models import Usuario
    from .models import CitaMatricula

    if not periodo.fecha_inicio_matricula:
        raise ValueError('El período no tiene fecha_inicio_matricula definida.')

    estudiantes = Usuario.objects.filter(rol_id='estudiante')
    ranking = []
    for estudiante in estudiantes:
        creditos_aprobados = Matricula.objects.filter(
            estudiante=estudiante,
            curso__evaluaciones__calificaciones__estudiante=estudiante,
            curso__evaluaciones__calificaciones__nota__gte=60,
        ).aggregate(total=Sum('curso__creditos'))['total'] or 0
        ranking.append((creditos_aprobados, estudiante))

    ranking.sort(key=lambda t: t[0], reverse=True)

    inicio_dia = timezone.make_aware(
        timezone.datetime.combine(periodo.fecha_inicio_matricula, timezone.datetime.min.time())
    ) if timezone.is_naive(timezone.now()) else timezone.datetime.combine(
        periodo.fecha_inicio_matricula, timezone.datetime.min.time(), tzinfo=timezone.get_current_timezone()
    )

    creadas = []
    for posicion, (creditos, estudiante) in enumerate(ranking):
        inicio = inicio_dia + timedelta(minutes=minutos_por_cita * posicion)
        fin = inicio + timedelta(minutes=minutos_por_cita)
        cita, _ = CitaMatricula.objects.update_or_create(
            estudiante=estudiante, periodo=periodo,
            defaults={
                'fecha_hora_inicio': inicio,
                'fecha_hora_fin': fin,
                'prioridad': posicion,
                'generada_automaticamente': True,
            }
        )
        creadas.append(cita)
    return creadas
