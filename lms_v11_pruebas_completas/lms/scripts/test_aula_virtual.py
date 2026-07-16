"""
Prueba de humo end-to-end del módulo aula_virtual.
Ejecutar con: python manage.py shell < scripts/test_aula_virtual.py
"""
import os, django, io
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_universitario.settings')

from django.test import Client
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from datetime import timedelta

from usuarios.models import Usuario
from cursos.models import Curso, Matricula
from evaluaciones.models import Evaluacion
from aula_virtual.models import (
    Tema, Recurso, Tarea, EntregaTarea, Foro, Discusion, MensajeForo,
    Cuestionario, Pregunta, OpcionPregunta, IntentoCuestionario,
    EventoCalendario, Conversacion, SesionAsistencia, RegistroAsistencia,
)

def ok(label, cond):
    print(f"{'OK ' if cond else 'FALLÓ'} — {label}")
    assert cond, label

admin = Usuario.objects.get(username='admin')
docente = Usuario.objects.filter(rol='docente').first()
estudiante = Usuario.objects.filter(rol='estudiante').first()
curso = Curso.objects.filter(docente=docente).first()
if not curso:
    curso = Curso.objects.first()
    curso.docente = docente
    curso.save()

Matricula.objects.get_or_create(estudiante=estudiante, curso=curso, defaults={'estado_id': 'confirmada'})
m = Matricula.objects.filter(estudiante=estudiante, curso=curso).first()
m.activa = True
m.estado_id = 'confirmada'
m.save()

cd = Client()
ce = Client()
assert cd.login(username=docente.username, password='docente1234')
assert ce.login(username=estudiante.username, password='est1234')

# 1. Contenido: tema + recurso
r = cd.post(f'/aula/curso/{curso.pk}/tema/nuevo/', {'titulo': 'Semana 1', 'descripcion': 'Intro', 'orden': 1})
ok('crear tema (302)', r.status_code == 302)
tema = Tema.objects.filter(curso=curso, titulo='Semana 1').first()
ok('tema creado', tema is not None)

archivo = SimpleUploadedFile('guia.txt', b'contenido de prueba', content_type='text/plain')
r = cd.post(f'/aula/tema/{tema.pk}/recurso/nuevo/', {
    'titulo': 'Guía de estudio', 'descripcion': '', 'tipo': 'archivo', 'archivo': archivo, 'url_externa': '', 'orden': 1
})
ok('crear recurso (302)', r.status_code == 302)
ok('recurso creado', Recurso.objects.filter(tema=tema).exists())

r = ce.get(f'/aula/curso/{curso.pk}/')
ok('estudiante ve aula (200)', r.status_code == 200)

# 2. Tarea con entrega
evaluacion = Evaluacion.objects.filter(curso=curso).first()
fecha_entrega = (timezone.now() + timedelta(days=7)).strftime('%Y-%m-%dT%H:%M')
r = cd.post(f'/aula/curso/{curso.pk}/tarea/nueva/', {
    'titulo': 'Tarea 1', 'instrucciones': 'Resolver ejercicios', 'puntos_maximos': 100,
    'fecha_entrega': fecha_entrega, 'permite_entrega_tardia': 'on',
})
ok('crear tarea (302)', r.status_code == 302)
tarea = Tarea.objects.filter(curso=curso, titulo='Tarea 1').first()
ok('tarea creada', tarea is not None)

entrega_file = SimpleUploadedFile('entrega.txt', b'mi entrega', content_type='text/plain')
r = ce.post(f'/aula/tarea/{tarea.pk}/', {'entregar': '1', 'archivo': entrega_file, 'comentario_estudiante': 'Listo'})
ok('entregar tarea (302)', r.status_code == 302)
entrega = EntregaTarea.objects.filter(tarea=tarea, estudiante=estudiante).first()
ok('entrega registrada', entrega is not None)

r = cd.post(f'/aula/entrega/{entrega.pk}/calificar/', {'nota': 95, 'comentario_docente': 'Muy bien'})
ok('calificar entrega (302)', r.status_code == 302)
entrega.refresh_from_db()
ok('entrega calificada', entrega.estado_id == 'calificada' and float(entrega.nota) == 95)

# 3. Foro
r = cd.post(f'/aula/curso/{curso.pk}/foro/nuevo/', {'titulo': 'Foro general', 'descripcion': 'Dudas'})
ok('crear foro (302)', r.status_code == 302)
foro = Foro.objects.filter(curso=curso).first()
r = ce.post(f'/aula/foro/{foro.pk}/discusion/nueva/', {'titulo': 'Duda ejercicio 3', 'mensaje_inicial': '¿Cómo se resuelve?'})
ok('crear discusion (302)', r.status_code == 302)
discusion = Discusion.objects.filter(foro=foro).first()
ok('mensaje inicial creado', MensajeForo.objects.filter(discusion=discusion).count() == 1)
r = cd.post(f'/aula/discusion/{discusion.pk}/', {'contenido': 'Se resuelve así...'})
ok('responder discusion (302)', r.status_code == 302)
ok('2 mensajes en discusion', MensajeForo.objects.filter(discusion=discusion).count() == 2)

# 4. Cuestionario autocalificado
r = cd.post(f'/aula/curso/{curso.pk}/cuestionario/nuevo/', {
    'titulo': 'Quiz 1', 'descripcion': '', 'intentos_permitidos': 2, 'publicado': 'on',
})
ok('crear cuestionario (302)', r.status_code == 302)
cuestionario = Cuestionario.objects.filter(curso=curso, titulo='Quiz 1').first()
ok('cuestionario creado', cuestionario is not None)

r = cd.post(f'/aula/cuestionario/{cuestionario.pk}/preguntas/', {
    'texto': '¿2+2?', 'tipo': 'opcion_multiple', 'puntos': 10, 'orden': 1
})
ok('crear pregunta (302)', r.status_code == 302)
pregunta = Pregunta.objects.filter(cuestionario=cuestionario).first()

r = cd.post(f'/aula/pregunta/{pregunta.pk}/opciones/', {
    'opciones-TOTAL_FORMS': '4', 'opciones-INITIAL_FORMS': '0',
    'opciones-MIN_NUM_FORMS': '0', 'opciones-MAX_NUM_FORMS': '1000',
    'opciones-0-texto': '3', 'opciones-0-es_correcta': '',
    'opciones-1-texto': '4', 'opciones-1-es_correcta': 'on',
    'opciones-2-texto': '5', 'opciones-2-es_correcta': '',
    'opciones-3-texto': '', 'opciones-3-es_correcta': '',
})
ok('guardar opciones (302)', r.status_code == 302)
opcion_correcta = OpcionPregunta.objects.get(pregunta=pregunta, texto='4')
ok('opcion correcta marcada', opcion_correcta.es_correcta)

r = ce.post(f'/aula/cuestionario/{cuestionario.pk}/iniciar/')
ok('iniciar intento (302)', r.status_code == 302)
intento = IntentoCuestionario.objects.filter(cuestionario=cuestionario, estudiante=estudiante).first()
r = ce.post(f'/aula/intento/{intento.pk}/resolver/', {f'pregunta_{pregunta.pk}': opcion_correcta.pk})
ok('resolver intento (302)', r.status_code == 302)
intento.refresh_from_db()
ok('intento autocalificado a 100', float(intento.nota) == 100.0)

# 5. Calendario
r = cd.post('/aula/calendario/nuevo/', {
    'titulo': 'Examen parcial', 'descripcion': '', 'tipo': 'examen',
    'fecha_inicio': fecha_entrega, 'curso': curso.pk,
})
ok('crear evento calendario (302)', r.status_code == 302)
ok('evento creado', EventoCalendario.objects.filter(titulo='Examen parcial').exists())
r = ce.get('/aula/calendario/')
ok('ver calendario estudiante (200)', r.status_code == 200)

# 6. Mensajería
r = ce.post('/aula/mensajes/nuevo/', {'destinatario': docente.pk, 'contenido': 'Profe, una consulta'})
ok('enviar mensaje nuevo (302)', r.status_code == 302)
conv = Conversacion.objects.filter(participantes=estudiante).filter(participantes=docente).first()
ok('conversacion creada', conv is not None)
r = cd.post(f'/aula/mensajes/{conv.pk}/', {'contenido': 'Dime'})
ok('responder mensaje (302)', r.status_code == 302)
ok('2 mensajes en conversacion', conv.mensajes.count() == 2)
r = ce.get('/aula/mensajes/')
ok('bandeja mensajes (200)', r.status_code == 200)

# 7. Asistencia
hoy = timezone.localdate().isoformat()
r = cd.post(f'/aula/curso/{curso.pk}/asistencia/nueva/', {'fecha': hoy})
ok('crear sesion asistencia (302)', r.status_code == 302)
sesion = SesionAsistencia.objects.filter(curso=curso, fecha=hoy).first()
ok('sesion creada', sesion is not None)
registros = RegistroAsistencia.objects.filter(sesion=sesion)
ok('registros por matricula generados', registros.filter(estudiante=estudiante).exists())

registro = registros.get(estudiante=estudiante)
registros_ordenados = list(registros.order_by('estudiante__first_name'))
post_data = {
    'registros-TOTAL_FORMS': str(len(registros_ordenados)), 'registros-INITIAL_FORMS': str(len(registros_ordenados)),
    'registros-MIN_NUM_FORMS': '0', 'registros-MAX_NUM_FORMS': '1000',
}
for i, reg in enumerate(registros_ordenados):
    estado = 'tardanza' if reg.pk == registro.pk else 'presente'
    post_data[f'registros-{i}-id'] = str(reg.pk)
    post_data[f'registros-{i}-estudiante'] = str(reg.estudiante_id)
    post_data[f'registros-{i}-estado'] = estado
    post_data[f'registros-{i}-observacion'] = 'Llegó 10 min tarde' if reg.pk == registro.pk else ''
r = cd.post(f'/aula/asistencia/{sesion.pk}/tomar/', post_data)
ok('tomar asistencia (302)', r.status_code == 302)
registro.refresh_from_db()
ok('estado de asistencia actualizado', registro.estado_id == 'tardanza')

r = ce.get(f'/aula/curso/{curso.pk}/mi-asistencia/')
ok('estudiante ve su asistencia (200)', r.status_code == 200)

print("\n✓ TODAS LAS PRUEBAS DE AULA_VIRTUAL PASARON CORRECTAMENTE.")
