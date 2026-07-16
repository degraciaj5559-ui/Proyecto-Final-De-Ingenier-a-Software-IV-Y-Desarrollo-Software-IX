"""
PRUEBAS UNITARIAS — app academico

Cubren Carrera, Grupo (turno) y Asignatura (unicidad de código por
carrera y prerrequisitos M2M).
"""
from django.db import IntegrityError, transaction
from django.test import TestCase

from academico.models import Anio, Asignatura, Grupo
from tests.factories import crear_carrera


class GrupoModelTests(TestCase):

    def test_get_turno_display_devuelve_nombre_legible(self):
        carrera = crear_carrera()
        anio = Anio.objects.get_or_create(numero=1)[0]
        grupo = Grupo.objects.create(codigo='1IS101', carrera=carrera, anio=anio, turno_id='vespertino')
        self.assertEqual(grupo.get_turno_display(), 'Vespertino')

    def test_turno_por_defecto_es_matutino(self):
        carrera = crear_carrera(codigo='TST-IS2')
        anio = Anio.objects.get_or_create(numero=2)[0]
        grupo = Grupo.objects.create(codigo='2IS201', carrera=carrera, anio=anio)
        self.assertEqual(grupo.turno_id, 'matutino')


class AsignaturaModelTests(TestCase):

    def setUp(self):
        self.carrera = crear_carrera()
        self.anio = Anio.objects.get_or_create(numero=1)[0]

    def test_codigo_unico_por_carrera_permite_repetir_en_otra_carrera(self):
        Asignatura.objects.create(codigo='MAT101', nombre='Cálculo I', carrera=self.carrera, anio=self.anio)
        otra_carrera = crear_carrera(codigo='TST-IE', nombre='Ingeniería Eléctrica de Prueba')
        # Mismo código de asignatura, pero en otra carrera: debe permitirse.
        asignatura_otra = Asignatura.objects.create(
            codigo='MAT101', nombre='Cálculo I', carrera=otra_carrera, anio=self.anio
        )
        self.assertEqual(asignatura_otra.codigo, 'MAT101')

    def test_codigo_duplicado_en_misma_carrera_falla(self):
        Asignatura.objects.create(codigo='MAT101', nombre='Cálculo I', carrera=self.carrera, anio=self.anio)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Asignatura.objects.create(
                    codigo='MAT101', nombre='Cálculo I (duplicado)', carrera=self.carrera, anio=self.anio
                )

    def test_prerrequisitos_relacion_no_simetrica(self):
        base = Asignatura.objects.create(codigo='MAT101', nombre='Cálculo I', carrera=self.carrera, anio=self.anio)
        avanzada = Asignatura.objects.create(
            codigo='MAT201', nombre='Cálculo II', carrera=self.carrera, anio=self.anio
        )
        avanzada.prerequisitos.add(base)

        self.assertIn(base, avanzada.prerequisitos.all())
        # No simétrica: 'base' no debe requerir a 'avanzada' automáticamente.
        self.assertNotIn(avanzada, base.prerequisitos.all())
        self.assertIn(avanzada, base.requisito_de.all())
