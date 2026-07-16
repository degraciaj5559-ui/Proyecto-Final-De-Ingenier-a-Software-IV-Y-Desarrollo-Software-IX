"""
Script de datos de prueba - LMS Universitario (VERSIÓN CORREGIDA)
Ejecutar con: python manage.py shell < scripts\cargar_datos_prueba_corregido.py

Nota: se reescribieron los bloques try/except del script original por
Curso.filter().first() / CarreraM.filter().first(), ya que los try/except
de varias líneas fallan al hacer pipe (<) hacia el shell interactivo de
Django en Windows.
"""
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_universitario.settings')

from usuarios.models import Usuario
from cursos.models import Curso, Matricula, PeriodoAcademico
from evaluaciones.models import Evaluacion, Calificacion
from notificaciones.models import Notificacion
from decimal import Decimal

print("Cargando datos de prueba...")

# ── Período académico ──────────────────────────────────────
periodo, _ = PeriodoAcademico.objects.get_or_create(
    nombre='I Semestre 2026',
    defaults={
        'fecha_inicio': '2026-03-01', 'fecha_fin': '2026-07-31', 'activo': True,
        'fecha_inicio_matricula': '2026-01-15', 'fecha_fin_matricula': '2026-02-15',
    }
)

# ── Administrador ──────────────────────────────────────────
admin, _ = Usuario.objects.get_or_create(
    username='admin',
    defaults={
        'first_name': 'Admin', 'last_name': 'Sistema',
        'email': 'admin@utp.ac.pa', 'rol_id': 'administrador', 'is_staff': True
    }
)
if _:
    admin.set_password('admin1234')
    admin.save()

# ── Docentes ───────────────────────────────────────────────
docente1, _ = Usuario.objects.get_or_create(
    username='mrivera',
    defaults={
        'first_name': 'Manuel', 'last_name': 'Rivera',
        'email': 'mrivera@utp.ac.pa', 'rol_id': 'docente'
    }
)
if _:
    docente1.set_password('docente1234')
    docente1.save()

docente2, _ = Usuario.objects.get_or_create(
    username='lmendoza',
    defaults={
        'first_name': 'Laura', 'last_name': 'Mendoza',
        'email': 'lmendoza@utp.ac.pa', 'rol_id': 'docente'
    }
)
if _:
    docente2.set_password('docente1234')
    docente2.save()

# ── Estudiantes ────────────────────────────────────────────
estudiantes_data = [
    ('jdegracia',  'José',    'De Gracia',  'jdegracia@utp.ac.pa'),
    ('aperez',     'Ana',     'Pérez',      'aperez@utp.ac.pa'),
    ('cgomez',     'Carlos',  'Gómez',      'cgomez@utp.ac.pa'),
    ('mrodriguez', 'María',   'Rodríguez',  'mrodriguez@utp.ac.pa'),
    ('lsanchez',   'Luis',    'Sánchez',    'lsanchez@utp.ac.pa'),
]
estudiantes = []
for username, fn, ln, email in estudiantes_data:
    est, created = Usuario.objects.get_or_create(
        username=username,
        defaults={'first_name': fn, 'last_name': ln, 'email': email, 'rol_id': 'estudiante'}
    )
    if created:
        est.set_password('est1234')
        est.save()
    estudiantes.append(est)

# ── Cursos ─────────────────────────────────────────────────
cursos_data = [
    ('IS-101', 'Introducción a la Programación', 'Fundamentos de programación con Python.', 3, docente1, 'L-Mi 7:00-8:30am'),
    ('IS-202', 'Bases de Datos', 'Diseño y gestión de bases de datos relacionales.', 4, docente1, 'Ma-Ju 9:00-10:30am'),
    ('IS-303', 'Desarrollo Web', 'Frontend y backend con tecnologías modernas.', 4, docente2, 'L-Mi 10:30-12:00m'),
    ('IS-404', 'Redes de Computadoras', 'Protocolos, topologías y seguridad en redes.', 3, docente2, 'Vi 7:00-10:00am'),
]
cursos = []
for codigo, nombre, desc, creditos, docente, horario in cursos_data:
    curso, _ = Curso.objects.get_or_create(
        codigo=codigo,
        defaults={
            'nombre': nombre, 'descripcion': desc, 'creditos': creditos,
            'docente': docente, 'periodo': periodo, 'horario': horario,
            'cupo_maximo': 30, 'activo': True
        }
    )
    cursos.append(curso)

# ── Matrículas ─────────────────────────────────────────────
for i, est in enumerate(estudiantes):
    Matricula.objects.get_or_create(
        estudiante=est, curso=cursos[i % 4],
        defaults={'estado_id': 'confirmada'}
    )
    Matricula.objects.get_or_create(
        estudiante=est, curso=cursos[(i + 1) % 4],
        defaults={'estado_id': 'confirmada'}
    )

# ── Evaluaciones ───────────────────────────────────────────
evaluaciones_por_curso = [
    ('Examen Parcial I', 'examen', Decimal('30.00')),
    ('Tarea Práctica 1', 'tarea', Decimal('20.00')),
    ('Proyecto Final', 'proyecto', Decimal('50.00')),
]
evaluaciones = []
for curso in cursos:
    for titulo, tipo, porcentaje in evaluaciones_por_curso:
        ev, _ = Evaluacion.objects.get_or_create(
            curso=curso, titulo=titulo,
            defaults={'tipo_id': tipo, 'porcentaje': porcentaje, 'fecha_entrega': '2026-06-30'}
        )
        evaluaciones.append(ev)

# ── Calificaciones ─────────────────────────────────────────
import random
random.seed(42)
for est in estudiantes:
    matriculas = Matricula.objects.filter(estudiante=est, activa=True)
    for m in matriculas:
        evs = Evaluacion.objects.filter(curso=m.curso)
        for ev in evs:
            nota = Decimal(str(round(random.uniform(60, 100), 2)))
            Calificacion.objects.get_or_create(
                evaluacion=ev, estudiante=est,
                defaults={'nota': nota, 'comentario': 'Registrado por sistema'}
            )

# ── Notificaciones de bienvenida ───────────────────────────
for est in estudiantes:
    Notificacion.objects.get_or_create(
        usuario=est, titulo='Bienvenido al LMS Universitario',
        defaults={
            'mensaje': 'Tu cuenta ha sido activada. Puedes matricularte en los cursos disponibles.',
            'tipo_id': 'success'
        }
    )

print("")
print("✓ Datos de prueba cargados exitosamente.")
print("")
print("Credenciales de acceso:")
print("  Administrador → usuario: admin        | contraseña: admin1234")
print("  Docente       → usuario: mrivera      | contraseña: docente1234")
print("  Docente       → usuario: lmendoza     | contraseña: docente1234")
print("  Estudiante    → usuario: jdegracia    | contraseña: est1234")
print("  Estudiante    → usuario: aperez       | contraseña: est1234")

# ── Carreras, Años, Grupos, Asignaturas, Horarios ─────────────
print("Cargando estructura académica...")

from academico.models import Carrera, Anio, Grupo, Asignatura, HorarioDia

# Años
for n in range(1, 6):
    Anio.objects.get_or_create(numero=n)

anio1 = Anio.objects.get(numero=1)
anio2 = Anio.objects.get(numero=2)
anio3 = Anio.objects.get(numero=3)

# Carreras
sis, _ = Carrera.objects.get_or_create(
    codigo='IS',
    defaults={'nombre': 'Ingeniería en Sistemas Computacionales',
              'descripcion': 'Carrera de sistemas de la UTP', 'activa': True}
)
civil, _ = Carrera.objects.get_or_create(
    codigo='IC',
    defaults={'nombre': 'Ingeniería Civil',
              'descripcion': 'Carrera de ingeniería civil UTP', 'activa': True}
)

# Grupos
g1, _ = Grupo.objects.get_or_create(codigo='1IS101', defaults={'carrera': sis, 'anio': anio1, 'turno_id': 'matutino'})
g2, _ = Grupo.objects.get_or_create(codigo='2GS241', defaults={'carrera': sis, 'anio': anio2, 'turno_id': 'matutino'})
g3, _ = Grupo.objects.get_or_create(codigo='3IS301', defaults={'carrera': sis, 'anio': anio3, 'turno_id': 'vespertino'})

# Asignaturas
asigs = [
    ('IS-101', 'Introducción a la Programación', 3, sis, anio1),
    ('IS-102', 'Matemáticas Discretas',          3, sis, anio1),
    ('IS-201', 'Estructuras de Datos',            4, sis, anio2),
    ('IS-202', 'Bases de Datos',                  4, sis, anio2),
    ('IS-301', 'Desarrollo Web',                  4, sis, anio3),
    ('IS-303', 'Redes de Computadoras',           3, sis, anio3),
]
asig_objs = {}
for cod, nom, cr, carr, an in asigs:
    a, _ = Asignatura.objects.get_or_create(
        codigo=cod,
        defaults={'nombre': nom, 'creditos': cr, 'carrera': carr, 'anio': an}
    )
    asig_objs[cod] = a

# Vincular cursos con asignatura y grupo (sin try/except: uso .filter().first())
from cursos.models import Curso
vinculos = [
    ('IS-101', 'IS-101', g1),
    ('IS-202', 'IS-202', g2),
    ('IS-303', 'IS-303', g3),
    ('IS-303', 'IS-301', g2),
]
for cod_curso, cod_asig, grupo in vinculos:
    curso = Curso.objects.filter(codigo=cod_curso).first()
    if curso:
        curso.asignatura = asig_objs.get(cod_asig)
        curso.grupo = grupo
        curso.save()

# Horarios (sin try/except)
from datetime import time
horarios_data = [
    ('IS-101', 'lunes',     time(7,0),  time(8,30),  'Aula 201'),
    ('IS-101', 'miercoles', time(7,0),  time(8,30),  'Aula 201'),
    ('IS-202', 'martes',    time(9,0),  time(10,30), 'Lab DB-1'),
    ('IS-202', 'jueves',    time(9,0),  time(10,30), 'Lab DB-1'),
    ('IS-303', 'lunes',     time(10,30),time(12,0),  'Aula 305'),
    ('IS-303', 'miercoles', time(10,30),time(12,0),  'Aula 305'),
]
for cod, dia, hi, hf, aula in horarios_data:
    curso = Curso.objects.filter(codigo=cod).first()
    if curso:
        HorarioDia.objects.get_or_create(
            curso=curso, dia_id=dia, hora_inicio=hi,
            defaults={'hora_fin': hf, 'aula': aula}
        )

print("✓ Estructura académica cargada (carreras, grupos, asignaturas, horarios).")

# Asignar períodos a las carreras (sin try/except)
print("Asignando períodos a carreras...")
periodo_activo = PeriodoAcademico.objects.filter(activo=True).first()
if periodo_activo:
    Carrera.objects.update(periodo=periodo_activo)
    print("  ✓ Período '" + periodo_activo.nombre + "' asignado a todas las carreras.")
else:
    print("  (Omitido: no hay período activo)")

# ── Facultades ─────────────────────────────────────────────
print("Cargando facultades...")

from facultades.models import Facultad

fis, _ = Facultad.objects.get_or_create(
    codigo='FISC',
    defaults={
        'nombre': 'Facultad de Ingeniería de Sistemas Computacionales',
        'descripcion': 'Formación de profesionales en tecnología, sistemas y desarrollo de software.',
        'mision': 'Formar ingenieros en sistemas computacionales con sólidas bases científicas, técnicas y humanísticas.',
        'vision': 'Ser la facultad líder en formación tecnológica de Panamá.',
        'activa': True,
    }
)
fic, _ = Facultad.objects.get_or_create(
    codigo='FICIV',
    defaults={
        'nombre': 'Facultad de Ingeniería Civil',
        'descripcion': 'Formación de ingenieros civiles con énfasis en infraestructura y construcción.',
        'activa': True,
    }
)

# Asignar facultad a carreras (sin try/except: uso .filter().first())
from academico.models import Carrera as CarreraM

sis_c = CarreraM.objects.filter(codigo='IS').first()
if sis_c:
    sis_c.facultad = fis
    sis_c.perfil_academico = 'El egresado de Ingeniería en Sistemas Computacionales será capaz de diseñar, desarrollar e implementar sistemas de información, con dominio de metodologías de desarrollo de software, bases de datos, redes y arquitecturas modernas.'
    sis_c.save()

civ_c = CarreraM.objects.filter(codigo='IC').first()
if civ_c:
    civ_c.facultad = fic
    civ_c.perfil_academico = 'El egresado de Ingeniería Civil estará capacitado para planificar, diseñar, construir y mantener obras de infraestructura, con dominio de estructuras, hidráulica, geotecnia y gestión de proyectos.'
    civ_c.save()

print("✓ Facultades cargadas y asignadas a carreras.")
print("")
print("✓✓✓ TODO EL PROCESO TERMINÓ CORRECTAMENTE ✓✓✓")