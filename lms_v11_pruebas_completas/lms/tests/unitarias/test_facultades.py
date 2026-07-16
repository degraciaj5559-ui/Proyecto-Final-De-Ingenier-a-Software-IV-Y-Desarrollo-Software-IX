"""
PRUEBAS UNITARIAS — app facultades

Cubren el modelo Facultad: representación en texto, unicidad de código
y valores por defecto.
"""
from django.db import IntegrityError, transaction
from django.test import TestCase

from facultades.models import Facultad


class FacultadModelTests(TestCase):

    def test_str_incluye_codigo_y_nombre(self):
        facultad = Facultad.objects.create(codigo='UNIT-FAC', nombre='Facultad de Ingeniería')
        self.assertIn('UNIT-FAC', str(facultad))
        self.assertIn('Facultad de Ingeniería', str(facultad))

    def test_activa_por_defecto_es_true(self):
        facultad = Facultad.objects.create(codigo='UNIT-FAC2', nombre='Facultad de Prueba')
        self.assertTrue(facultad.activa)

    def test_codigo_duplicado_falla(self):
        Facultad.objects.create(codigo='UNIT-DUP', nombre='Primera')
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Facultad.objects.create(codigo='UNIT-DUP', nombre='Segunda')

    def test_orden_por_nombre(self):
        Facultad.objects.create(codigo='UNIT-Z', nombre='Zeta')
        Facultad.objects.create(codigo='UNIT-A', nombre='Alfa')
        nombres = list(Facultad.objects.filter(codigo__startswith='UNIT-').values_list('nombre', flat=True))
        self.assertEqual(nombres, sorted(nombres))
