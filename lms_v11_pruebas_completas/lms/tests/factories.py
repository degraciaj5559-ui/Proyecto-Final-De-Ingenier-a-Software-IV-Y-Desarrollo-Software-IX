"""
Utilidades compartidas para crear datos de prueba (equivalente ligero a
"factories") usados por las pruebas unitarias, de integración, de sistema
y de regresión.

Se centralizan aquí para que:
  1. Todas las pruebas construyan los objetos de la misma manera (evita
     duplicación y datos inconsistentes entre módulos de prueba).
  2. Si el modelo cambia, solo hay que actualizar este archivo.
"""
from datetime import date, timedelta

from django.contrib.auth import get_user_model

from academico.models import Carrera
from cursos.models import Curso, PeriodoAcademico, Matricula
from evaluaciones.models import Evaluacion
from facultades.models import Facultad

Usuario = get_user_model()


def crear_usuario(username, rol='estudiante', **extra):
    defaults = dict(
        first_name='Nombre',
        last_name='Apellido',
        email=f'{username}@example.com',
        rol_id=rol,
    )
    defaults.update(extra)
    user = Usuario(username=username, **defaults)
    user.set_password('ClaveSegura123')
    user.save()
    return user


def crear_facultad(codigo='TST-FAC', nombre='Facultad de Prueba'):
    facultad, _ = Facultad.objects.get_or_create(codigo=codigo, defaults={'nombre': nombre})
    return facultad


def crear_periodo(nombre='2026-1', dias_matricula_pasados=False, **extra):
    hoy = date.today()
    defaults = dict(
        nombre=nombre,
        fecha_inicio=hoy - timedelta(days=30),
        fecha_fin=hoy + timedelta(days=90),
        activo=True,
        fecha_inicio_matricula=hoy - timedelta(days=10),
        fecha_fin_matricula=(hoy - timedelta(days=5)) if dias_matricula_pasados else (hoy + timedelta(days=10)),
    )
    defaults.update(extra)
    return PeriodoAcademico.objects.create(**defaults)


def crear_carrera(facultad=None, codigo='TST-IS', nombre='Carrera de Prueba'):
    facultad = facultad or crear_facultad()
    return Carrera.objects.create(codigo=codigo, nombre=nombre, facultad=facultad)


def crear_curso(periodo=None, docente=None, codigo='CS101', cupo_maximo=2, **extra):
    periodo = periodo or crear_periodo()
    defaults = dict(
        codigo=codigo,
        nombre='Curso de Prueba',
        creditos=3,
        docente=docente,
        periodo=periodo,
        cupo_maximo=cupo_maximo,
        activo=True,
    )
    defaults.update(extra)
    return Curso.objects.create(**defaults)


def crear_evaluacion(curso=None, tipo='tarea', porcentaje='20.00', **extra):
    curso = curso or crear_curso()
    defaults = dict(
        curso=curso,
        titulo='Evaluación de prueba',
        tipo_id=tipo,
        porcentaje=porcentaje,
    )
    defaults.update(extra)
    return Evaluacion.objects.create(**defaults)


def crear_matricula(estudiante=None, curso=None, estado='carrito', **extra):
    estudiante = estudiante or crear_usuario('estudiante_factory')
    curso = curso or crear_curso()
    defaults = dict(estudiante=estudiante, curso=curso, estado_id=estado)
    defaults.update(extra)
    return Matricula.objects.create(**defaults)
