"""
PRUEBAS UNITARIAS — app aula_virtual

Cubren los modelos centrales del aula virtual: contenido (Tema),
tareas y su calificación (Tarea/EntregaTarea, incluida la
sincronización con evaluaciones.Calificacion cuando la tarea está
vinculada a una Evaluación), y foros (Foro/Discusion/MensajeForo).
"""
from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from aula_virtual.models import Discusion, EntregaTarea, Foro, MensajeForo, Tarea, Tema
from evaluaciones.models import Calificacion
from tests.factories import crear_curso, crear_evaluacion, crear_usuario


class TemaModelTests(TestCase):

    def test_str_incluye_codigo_curso_y_titulo(self):
        curso = crear_curso(codigo='AV101')
        tema = Tema.objects.create(curso=curso, titulo='Semana 1')
        self.assertIn('AV101', str(tema))
        self.assertIn('Semana 1', str(tema))

    def test_orden_por_defecto_es_cero(self):
        curso = crear_curso(codigo='AV102')
        tema = Tema.objects.create(curso=curso, titulo='Introducción')
        self.assertEqual(tema.orden, 0)


class TareaModelTests(TestCase):

    def setUp(self):
        self.curso = crear_curso(codigo='AV201')
        self.docente = crear_usuario('docente_tarea', rol='docente')
        self.estudiante = crear_usuario('estudiante_tarea', rol='estudiante')

    def _crear_tarea(self, **extra):
        defaults = dict(
            curso=self.curso,
            titulo='Tarea 1',
            fecha_entrega=timezone.now() + timedelta(days=7),
            creado_por=self.docente,
        )
        defaults.update(extra)
        return Tarea.objects.create(**defaults)

    def test_vencida_false_si_la_fecha_limite_no_ha_pasado(self):
        tarea = self._crear_tarea()
        self.assertFalse(tarea.vencida())

    def test_vencida_true_si_la_fecha_limite_ya_paso(self):
        tarea = self._crear_tarea(fecha_entrega=timezone.now() - timedelta(days=1))
        self.assertTrue(tarea.vencida())

    def test_total_entregas_cuenta_las_entregas_asociadas(self):
        tarea = self._crear_tarea()
        self.assertEqual(tarea.total_entregas(), 0)
        EntregaTarea.objects.create(tarea=tarea, estudiante=self.estudiante, archivo='aula/entregas/x.txt')
        self.assertEqual(tarea.total_entregas(), 1)

    def test_no_permite_doble_entrega_del_mismo_estudiante(self):
        tarea = self._crear_tarea()
        EntregaTarea.objects.create(tarea=tarea, estudiante=self.estudiante, archivo='aula/entregas/x.txt')
        with self.assertRaises(Exception):
            EntregaTarea.objects.create(tarea=tarea, estudiante=self.estudiante, archivo='aula/entregas/y.txt')


class EntregaTareaCalificacionTests(TestCase):
    """La calificación de una entrega debe sincronizarse con
    evaluaciones.Calificacion cuando la tarea está vinculada a una
    Evaluacion existente (para no duplicar la nota en dos tablas)."""

    def setUp(self):
        self.curso = crear_curso(codigo='AV301')
        self.docente = crear_usuario('docente_calif', rol='docente')
        self.estudiante = crear_usuario('estudiante_calif', rol='estudiante')
        self.evaluacion = crear_evaluacion(curso=self.curso, titulo='Proyecto final')
        self.tarea = Tarea.objects.create(
            curso=self.curso, titulo='Entrega final',
            fecha_entrega=timezone.now() + timedelta(days=3),
            creado_por=self.docente, evaluacion=self.evaluacion,
        )
        self.entrega = EntregaTarea.objects.create(
            tarea=self.tarea, estudiante=self.estudiante, archivo='aula/entregas/final.txt'
        )

    def test_calificar_actualiza_el_estado_y_la_nota_de_la_entrega(self):
        self.entrega.calificar(85, comentario='Buen trabajo')
        self.entrega.refresh_from_db()
        self.assertEqual(self.entrega.estado_id, 'calificada')
        self.assertEqual(float(self.entrega.nota), 85.0)

    def test_calificar_crea_calificacion_en_evaluaciones_si_hay_evaluacion_vinculada(self):
        self.entrega.calificar(90, comentario='Excelente')
        calificacion = Calificacion.objects.get(evaluacion=self.evaluacion, estudiante=self.estudiante)
        self.assertEqual(float(calificacion.nota), 90.0)

    def test_es_tardia_false_si_se_entrego_antes_del_limite(self):
        self.assertFalse(self.entrega.es_tardia())


class ForoModelTests(TestCase):

    def setUp(self):
        self.curso = crear_curso(codigo='AV401')
        self.docente = crear_usuario('docente_foro', rol='docente')
        self.estudiante = crear_usuario('estudiante_foro', rol='estudiante')

    def test_total_discusiones_cuenta_discusiones_del_foro(self):
        foro = Foro.objects.create(curso=self.curso, titulo='Dudas generales', creado_por=self.docente)
        self.assertEqual(foro.total_discusiones(), 0)
        Discusion.objects.create(foro=foro, titulo='¿Cuándo es el examen?', creado_por=self.estudiante)
        self.assertEqual(foro.total_discusiones(), 1)

    def test_total_respuestas_cuenta_mensajes_de_la_discusion(self):
        foro = Foro.objects.create(curso=self.curso, titulo='Dudas generales', creado_por=self.docente)
        discusion = Discusion.objects.create(foro=foro, titulo='Tema', creado_por=self.estudiante)
        self.assertEqual(discusion.total_respuestas(), 0)
        MensajeForo.objects.create(discusion=discusion, autor=self.docente, contenido='Respuesta del docente')
        self.assertEqual(discusion.total_respuestas(), 1)

    def test_discusiones_fijadas_aparecen_primero(self):
        foro = Foro.objects.create(curso=self.curso, titulo='Anuncios', creado_por=self.docente)
        normal = Discusion.objects.create(foro=foro, titulo='Normal', creado_por=self.estudiante)
        fijada = Discusion.objects.create(foro=foro, titulo='Importante', creado_por=self.docente, fijado=True)
        primera = foro.discusiones.all().first()
        self.assertEqual(primera.pk, fijada.pk)
        self.assertNotEqual(primera.pk, normal.pk)
