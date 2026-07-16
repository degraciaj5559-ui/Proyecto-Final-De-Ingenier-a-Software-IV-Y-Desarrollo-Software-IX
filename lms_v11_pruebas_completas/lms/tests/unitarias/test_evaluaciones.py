"""
PRUEBAS UNITARIAS — app evaluaciones

Cubren Evaluacion (tipo, porcentaje) y Calificacion (letra, aprobado,
límites de nota 0-100, unicidad evaluación+estudiante).
"""
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from evaluaciones.models import Calificacion
from tests.factories import crear_curso, crear_evaluacion, crear_usuario


class EvaluacionModelTests(TestCase):

    def test_get_tipo_display_devuelve_nombre_legible(self):
        evaluacion = crear_evaluacion(tipo='examen')
        self.assertEqual(evaluacion.get_tipo_display(), 'Examen')

    def test_str_incluye_codigo_curso_y_titulo(self):
        curso = crear_curso(codigo='CS321')
        evaluacion = crear_evaluacion(curso=curso, titulo='Parcial 1')
        self.assertIn('CS321', str(evaluacion))
        self.assertIn('Parcial 1', str(evaluacion))


class CalificacionModelTests(TestCase):

    def setUp(self):
        self.evaluacion = crear_evaluacion()
        self.estudiante = crear_usuario('calif_est')

    def _calificar(self, nota):
        return Calificacion.objects.create(
            evaluacion=self.evaluacion, estudiante=self.estudiante, nota=Decimal(nota)
        )

    def test_get_letra_rangos(self):
        self.assertEqual(self._calificar('95').get_letra(), 'A')

    def test_get_letra_b(self):
        c = Calificacion(evaluacion=self.evaluacion, estudiante=self.estudiante, nota=Decimal('85'))
        self.assertEqual(c.get_letra(), 'B')

    def test_get_letra_c(self):
        c = Calificacion(evaluacion=self.evaluacion, estudiante=self.estudiante, nota=Decimal('75'))
        self.assertEqual(c.get_letra(), 'C')

    def test_get_letra_d(self):
        c = Calificacion(evaluacion=self.evaluacion, estudiante=self.estudiante, nota=Decimal('65'))
        self.assertEqual(c.get_letra(), 'D')

    def test_get_letra_f(self):
        c = Calificacion(evaluacion=self.evaluacion, estudiante=self.estudiante, nota=Decimal('40'))
        self.assertEqual(c.get_letra(), 'F')

    def test_aprobado_true_desde_60(self):
        c = Calificacion(evaluacion=self.evaluacion, estudiante=self.estudiante, nota=Decimal('60'))
        self.assertTrue(c.aprobado())

    def test_aprobado_false_bajo_60(self):
        c = Calificacion(evaluacion=self.evaluacion, estudiante=self.estudiante, nota=Decimal('59.99'))
        self.assertFalse(c.aprobado())

    def test_nota_mayor_a_100_no_es_valida(self):
        c = Calificacion(evaluacion=self.evaluacion, estudiante=self.estudiante, nota=Decimal('150'))
        with self.assertRaises(ValidationError):
            c.full_clean()

    def test_nota_negativa_no_es_valida(self):
        c = Calificacion(evaluacion=self.evaluacion, estudiante=self.estudiante, nota=Decimal('-1'))
        with self.assertRaises(ValidationError):
            c.full_clean()

    def test_no_permite_doble_calificacion_misma_evaluacion(self):
        self._calificar('80')
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self._calificar('90')
