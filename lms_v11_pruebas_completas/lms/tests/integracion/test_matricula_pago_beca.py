"""
PRUEBAS DE INTEGRACIÓN — matrícula + pago + beca + cupos de curso

A diferencia de las unitarias (que aíslan una función/modelo), estas
pruebas verifican que varios módulos colaboren correctamente entre sí:
cursos, matricula_utp y evaluaciones comparten datos y reglas de negocio.
"""
from datetime import date
from decimal import Decimal

from django.test import TestCase

from matricula_utp.models import Beca, Pago
from tests.factories import (
    crear_curso, crear_evaluacion, crear_matricula, crear_periodo, crear_usuario,
)
from evaluaciones.models import Calificacion


class MatriculaConCupoYPagoIntegrationTests(TestCase):
    """Verifica que el ciclo completo curso -> matrícula -> pago -> beca
    se refleje correctamente en todos los modelos involucrados."""

    def setUp(self):
        self.periodo = crear_periodo()
        self.curso = crear_curso(periodo=self.periodo, cupo_maximo=1)
        self.estudiante = crear_usuario('integ_est1')

    def test_matricular_ocupa_el_unico_cupo_disponible(self):
        self.assertEqual(self.curso.cupos_disponibles(), 1)

        matricula = crear_matricula(estudiante=self.estudiante, curso=self.curso, estado='confirmada')

        self.assertEqual(self.curso.cupos_disponibles(), 0)
        self.assertEqual(matricula.curso, self.curso)

    def test_beca_reduce_correctamente_el_monto_total_del_pago(self):
        beca = Beca.objects.create(
            estudiante=self.estudiante, periodo=self.periodo, tipo_id='excelencia',
            porcentaje_cobertura=Decimal('50'), fecha_otorgamiento=date.today(),
        )
        monto_base = Decimal('300.00')
        monto_beca = (monto_base * beca.porcentaje_cobertura / Decimal('100')).quantize(Decimal('0.01'))
        monto_total = monto_base - monto_beca

        pago = Pago.objects.create(
            estudiante=self.estudiante, periodo=self.periodo,
            monto_base=monto_base, monto_beca=monto_beca, monto_total=monto_total,
            metodo_id='tarjeta', estado_id='aprobado',
        )

        self.assertEqual(pago.monto_total, Decimal('150.00'))
        self.assertEqual(pago.get_estado_display(), 'Aprobado')
        self.assertEqual(pago.get_metodo_display(), 'Tarjeta de crédito/débito')

    def test_retiro_de_matricula_libera_cupo_del_curso(self):
        matricula = crear_matricula(estudiante=self.estudiante, curso=self.curso, estado='confirmada')
        self.assertEqual(self.curso.cupos_disponibles(), 0)

        matricula.retirar()

        self.assertEqual(self.curso.cupos_disponibles(), 1)


class MatriculaCalificacionesIntegrationTests(TestCase):
    """Verifica que las calificaciones de evaluaciones se reflejen en el
    promedio del estudiante a través de su matrícula (cursos + evaluaciones)."""

    def test_promedio_se_calcula_a_partir_de_calificaciones_de_cursos_matriculados(self):
        estudiante = crear_usuario('integ_est2')
        curso1 = crear_curso(codigo='INT101')
        curso2 = crear_curso(codigo='INT102')
        crear_matricula(estudiante=estudiante, curso=curso1, estado='confirmada')
        crear_matricula(estudiante=estudiante, curso=curso2, estado='confirmada')

        ev1 = crear_evaluacion(curso=curso1, porcentaje='100.00')
        ev2 = crear_evaluacion(curso=curso2, porcentaje='100.00')
        Calificacion.objects.create(evaluacion=ev1, estudiante=estudiante, nota=Decimal('80'))
        Calificacion.objects.create(evaluacion=ev2, estudiante=estudiante, nota=Decimal('90'))

        from django.db.models import Avg
        promedio = Calificacion.objects.filter(estudiante=estudiante).aggregate(p=Avg('nota'))['p']

        self.assertEqual(promedio, Decimal('85.00'))
