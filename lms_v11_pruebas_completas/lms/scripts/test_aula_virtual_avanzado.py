"""
Prueba de humo end-to-end de las funciones avanzadas del aula virtual.
Ejecutar con: python manage.py shell < scripts/test_aula_virtual_avanzado.py
"""
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_universitario.settings')

from django.test import Client
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from datetime import timedelta

from usuarios.models import Usuario
from cursos.models import Curso, Matricula, PeriodoAcademico
from aula_virtual.models import (
    Tema, Recurso, TerminoGlosario, Rubrica, CriterioRubrica,
    Tarea, EntregaTarea, SimilitudEntrega,
    Taller, EntregaTaller, AsignacionRevision, RevisionPar,
    GrupoCurso, MiembroGrupoCurso,
    RequisitoAcceso, Cuestionario, Pregunta, OpcionPregunta,
    SesionVirtual, EventoCalendario,
)


def ok(label, cond):
    print(f"{'OK ' if cond else 'FALLÓ'} — {label}")
    assert cond, label


docente = Usuario.objects.filter(rol='docente').first()
estudiantes = list(Usuario.objects.filter(rol='estudiante')[:2])
est1, est2 = estudiantes[0], estudiantes[1]
curso = Curso.objects.filter(docente=docente).first() or Curso.objects.first()
curso.docente = docente
curso.save()

for est in [est1, est2]:
    m, _ = Matricula.objects.get_or_create(estudiante=est, curso=curso, defaults={'estado_id': 'confirmada'})
    m.activa = True
    m.estado_id = 'confirmada'
    m.save()

cd = Client(); cd.login(username=docente.username, password='docente1234')
ce1 = Client(); ce1.login(username=est1.username, password='est1234')
ce2 = Client(); ce2.login(username=est2.username, password='est1234')

tema = Tema.objects.create(curso=curso, titulo='Semana Avanzada', orden=99)

# 1. Recurso tipo Página
r = cd.post(f'/aula/tema/{tema.pk}/recurso/nuevo/', {
    'titulo': 'Página de bienvenida', 'descripcion': '', 'tipo': 'pagina',
    'url_externa': '', 'contenido_html': '<p>Hola <b>mundo</b></p>', 'orden': 1,
})
ok('crear recurso página (302)', r.status_code == 302)
pagina = Recurso.objects.filter(tema=tema, tipo_id='pagina').first()
ok('página creada con contenido', pagina is not None and 'Hola' in pagina.contenido_html)
r = ce1.get(f'/aula/recurso/{pagina.pk}/')
ok('estudiante ve página (200)', r.status_code == 200)

# 2. Glosario
r = cd.post(f'/aula/curso/{curso.pk}/glosario/nuevo/', {'termino': 'API', 'definicion': 'Interfaz de programación'})
ok('crear término glosario (302)', r.status_code == 302)
ok('término creado', TerminoGlosario.objects.filter(curso=curso, termino='API').exists())
r = ce1.get(f'/aula/curso/{curso.pk}/glosario/')
ok('estudiante ve glosario (200)', r.status_code == 200)

# 3. Rúbrica + criterios
r = cd.post(f'/aula/curso/{curso.pk}/rubricas/nueva/', {'nombre': 'Rúbrica Ensayo'})
ok('crear rúbrica (302)', r.status_code == 302)
rubrica = Rubrica.objects.filter(curso=curso, nombre='Rúbrica Ensayo').first()
ok('rúbrica creada', rubrica is not None)

r = cd.post(f'/aula/rubrica/{rubrica.pk}/criterios/', {
    'criterios-TOTAL_FORMS': '3', 'criterios-INITIAL_FORMS': '0',
    'criterios-MIN_NUM_FORMS': '0', 'criterios-MAX_NUM_FORMS': '1000',
    'criterios-0-nombre': 'Contenido', 'criterios-0-descripcion': '', 'criterios-0-puntos_maximos': '60', 'criterios-0-orden': '1',
    'criterios-1-nombre': 'Ortografía', 'criterios-1-descripcion': '', 'criterios-1-puntos_maximos': '40', 'criterios-1-orden': '2',
    'criterios-2-nombre': '', 'criterios-2-descripcion': '', 'criterios-2-puntos_maximos': '10', 'criterios-2-orden': '0',
})
ok('guardar criterios (302)', r.status_code == 302)
ok('2 criterios creados', CriterioRubrica.objects.filter(rubrica=rubrica).count() == 2)
ok('puntos totales = 100', rubrica.puntos_totales() == 100)

# 4. Tarea con rúbrica + calificar con rúbrica
fecha_entrega = (timezone.now() + timedelta(days=5)).strftime('%Y-%m-%dT%H:%M')
r = cd.post(f'/aula/curso/{curso.pk}/tarea/nueva/', {
    'titulo': 'Ensayo final', 'instrucciones': 'Escribe un ensayo', 'puntos_maximos': 100,
    'rubrica': rubrica.pk, 'fecha_entrega': fecha_entrega, 'permite_entrega_tardia': 'on',
})
ok('crear tarea con rúbrica (302)', r.status_code == 302)
tarea = Tarea.objects.filter(curso=curso, titulo='Ensayo final').first()
ok('tarea vinculada a rúbrica', tarea.rubrica_id == rubrica.pk)

archivo1 = SimpleUploadedFile('ensayo1.txt', b'Este es mi ensayo sobre la vida universitaria y sus retos diarios.', content_type='text/plain')
r = ce1.post(f'/aula/tarea/{tarea.pk}/', {'entregar': '1', 'archivo': archivo1, 'comentario_estudiante': ''})
ok('est1 entrega tarea (302)', r.status_code == 302)
archivo2 = SimpleUploadedFile('ensayo2.txt', b'Este es mi ensayo sobre la vida universitaria y sus grandes retos diarios.', content_type='text/plain')
r = ce2.post(f'/aula/tarea/{tarea.pk}/', {'entregar': '1', 'archivo': archivo2, 'comentario_estudiante': ''})
ok('est2 entrega tarea (302)', r.status_code == 302)

entrega1 = EntregaTarea.objects.get(tarea=tarea, estudiante=est1)
criterios = list(rubrica.criterios.all())
r = cd.post(f'/aula/entrega/{entrega1.pk}/calificar-rubrica/', {
    f'criterio_{criterios[0].id}': '55', f'criterio_{criterios[1].id}': '35', 'comentario_docente': 'Buen trabajo',
})
ok('calificar con rúbrica (302)', r.status_code == 302)
entrega1.refresh_from_db()
ok('nota calculada desde rúbrica (90)', float(entrega1.nota) == 90.0)

# 5. Similitud entre entregas
r = cd.get(f'/aula/tarea/{tarea.pk}/similitud/verificar/')
ok('verificar similitud (302)', r.status_code == 302)
ok('similitud registrada', SimilitudEntrega.objects.filter(tarea=tarea).exists())
sim = SimilitudEntrega.objects.filter(tarea=tarea).first()
ok('similitud > 50% (textos parecidos)', float(sim.porcentaje) > 50)

# 6. Grupos del curso
r = cd.post(f'/aula/curso/{curso.pk}/grupos/nuevo/', {'nombre': 'Grupo 1'})
ok('crear grupo (302)', r.status_code == 302)
grupo = GrupoCurso.objects.filter(curso=curso, nombre='Grupo 1').first()
r = cd.post(f'/aula/grupo/{grupo.pk}/miembros/', {'estudiantes': [est1.pk, est2.pk]})
ok('actualizar miembros (302)', r.status_code == 302)
ok('2 miembros en grupo', MiembroGrupoCurso.objects.filter(grupo=grupo).count() == 2)

# 7. Cuestionario + Requisito de acceso sobre un Tema
r = cd.post(f'/aula/curso/{curso.pk}/cuestionario/nuevo/', {
    'titulo': 'Quiz requisito', 'descripcion': '', 'intentos_permitidos': 1, 'publicado': 'on',
})
cuestionario_req = Cuestionario.objects.filter(curso=curso, titulo='Quiz requisito').first()
pregunta = Pregunta.objects.create(cuestionario=cuestionario_req, texto='¿1+1?', tipo_id='opcion_multiple', puntos=10)
op_correcta = OpcionPregunta.objects.create(pregunta=pregunta, texto='2', es_correcta=True)
OpcionPregunta.objects.create(pregunta=pregunta, texto='3', es_correcta=False)

tema2 = Tema.objects.create(curso=curso, titulo='Tema Bloqueado', orden=100)
r = cd.post(f'/aula/requisito/tema/{tema2.pk}/nuevo/', {
    'cuestionario_requisito': cuestionario_req.pk, 'nota_minima': 80,
})
ok('crear requisito de acceso (302)', r.status_code == 302)
ok('requisito guardado', RequisitoAcceso.objects.filter(object_id=tema2.pk).exists())

r = ce1.get(f'/aula/curso/{curso.pk}/')
contenido = r.content.decode()
ok('tema bloqueado se muestra con candado', 'Tema Bloqueado' in contenido and 'bloqueado' in contenido.lower())

r = ce1.post(f'/aula/cuestionario/{cuestionario_req.pk}/iniciar/')
from aula_virtual.models import IntentoCuestionario
intento = IntentoCuestionario.objects.filter(cuestionario=cuestionario_req, estudiante=est1).first()
ce1.post(f'/aula/intento/{intento.pk}/resolver/', {f'pregunta_{pregunta.pk}': op_correcta.pk})
intento.refresh_from_db()
ok('est1 aprobó el quiz requisito (100)', float(intento.nota) == 100.0)

r = ce1.get(f'/aula/curso/{curso.pk}/')
ok('tema ya no aparece bloqueado tras aprobar', 'está bloqueado' not in r.content.decode())

# 8. Taller (evaluación por pares)
fecha_ent = (timezone.now() + timedelta(days=1)).strftime('%Y-%m-%dT%H:%M')
fecha_rev = (timezone.now() + timedelta(days=3)).strftime('%Y-%m-%dT%H:%M')
r = cd.post(f'/aula/curso/{curso.pk}/taller/nuevo/', {
    'rubrica': rubrica.pk, 'titulo': 'Taller colaborativo', 'instrucciones': 'Trabaja en equipo',
    'fecha_entrega': fecha_ent, 'fecha_fin_revision': fecha_rev, 'revisiones_por_estudiante': 1,
})
ok('crear taller (302)', r.status_code == 302)
taller = Taller.objects.filter(curso=curso, titulo='Taller colaborativo').first()

r = ce1.post(f'/aula/taller/{taller.pk}/', {'entregar': '1', 'texto': 'Mi aporte al taller'})
ok('est1 entrega taller (302)', r.status_code == 302)
r = ce2.post(f'/aula/taller/{taller.pk}/', {'entregar': '1', 'texto': 'Mi aporte al taller también'})
ok('est2 entrega taller (302)', r.status_code == 302)

r = cd.get(f'/aula/taller/{taller.pk}/asignar-revisiones/')
ok('asignar revisiones (302)', r.status_code == 302)
ok('asignaciones creadas', AsignacionRevision.objects.filter(taller=taller).count() >= 2)

asignacion_de_est1 = AsignacionRevision.objects.filter(taller=taller, revisor=est1).first()
criterios_ids = [c.id for c in rubrica.criterios.all()]
r = ce1.post(f'/aula/revision/{asignacion_de_est1.pk}/', {
    f'criterio_{criterios_ids[0]}': '50', f'criterio_{criterios_ids[1]}': '30', 'comentario_general': 'Buen trabajo compañero',
})
ok('est1 envía revisión (302)', r.status_code == 302)
revision = RevisionPar.objects.filter(asignacion=asignacion_de_est1).first()
ok('revisión completada', revision.completada)
ok('nota de revisión calculada (80)', revision.nota_calculada() == 80.0)

# 9. Videoconferencia + aparece en calendario
fecha_video = (timezone.now() + timedelta(days=2)).strftime('%Y-%m-%dT%H:%M')
r = cd.post(f'/aula/curso/{curso.pk}/sesion-virtual/nueva/', {
    'plataforma': 'zoom', 'titulo': 'Clase en vivo', 'url_reunion': 'https://zoom.us/j/123456',
    'fecha_hora': fecha_video, 'duracion_minutos': 60,
})
ok('crear sesión virtual (302)', r.status_code == 302)
ok('sesión virtual creada', SesionVirtual.objects.filter(curso=curso, titulo='Clase en vivo').exists())
r = ce1.get('/aula/calendario/')
ok('sesión virtual aparece en calendario', 'Clase en vivo' in r.content.decode())

# 10. Exportar calendario .ics
r = ce1.get('/aula/calendario.ics')
ok('exportar ics (200)', r.status_code == 200)
ok('contenido ics válido', r.content.decode().startswith('BEGIN:VCALENDAR'))

# 11. Notificaciones JSON (polling)
r = ce1.get('/notificaciones/no-leidas.json')
ok('endpoint notificaciones json (200)', r.status_code == 200)
ok('json tiene campo total', 'total' in r.json())

# 12. Duplicar curso
periodo_nuevo = PeriodoAcademico.objects.create(
    nombre='II Semestre 2026', fecha_inicio=timezone.now().date(), fecha_fin=timezone.now().date() + timedelta(days=120)
)
r = cd.post(f'/aula/curso/{curso.pk}/duplicar/', {'codigo': f'{curso.codigo}-DUP', 'periodo': periodo_nuevo.pk})
ok('duplicar curso (302)', r.status_code == 302)
nuevo_curso = Curso.objects.filter(codigo=f'{curso.codigo}-DUP').first()
ok('curso duplicado existe', nuevo_curso is not None)
ok('temas copiados', Tema.objects.filter(curso=nuevo_curso).count() == Tema.objects.filter(curso=curso).count())
ok('tareas copiadas', Tarea.objects.filter(curso=nuevo_curso).count() == Tarea.objects.filter(curso=curso).count())
ok('entregas NO copiadas (datos de estudiantes)', not EntregaTarea.objects.filter(tarea__curso=nuevo_curso).exists())

print("\n✓ TODAS LAS PRUEBAS AVANZADAS DE AULA_VIRTUAL PASARON CORRECTAMENTE.")
