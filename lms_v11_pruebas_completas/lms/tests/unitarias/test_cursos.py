"""
PRUEBAS UNITARIAS — app cursos

Cubren Curso (cupos disponibles/inscritos) y Matricula (transiciones de
estado confirmar()/retirar()).
"""
from django.test import TestCase
from django.db import IntegrityError, transaction

from tests.factories import crear_curso, crear_usuario, crear_matricula


class CursoModelTests(TestCase):

    def test_cupos_disponibles_disminuye_con_matriculas_activas(self):
        curso = crear_curso(cupo_maximo=2)
        self.assertEqual(curso.cupos_disponibles(), 2)

        estudiante = crear_usuario('c_est1')
        crear_matricula(estudiante=estudiante, curso=curso, estado='confirmada', activa=True)

        self.assertEqual(curso.estudiantes_inscritos(), 1)
        self.assertEqual(curso.cupos_disponibles(), 1)

    def test_matricula_inactiva_no_cuenta_como_inscrita(self):
        curso = crear_curso(cupo_maximo=3)
        estudiante = crear_usuario('c_est2')
        crear_matricula(estudiante=estudiante, curso=curso, estado='retirada', activa=False)

        self.assertEqual(curso.estudiantes_inscritos(), 0)
        self.assertEqual(curso.cupos_disponibles(), 3)

    def test_str_incluye_codigo_y_nombre(self):
        curso = crear_curso(codigo='CS999', nombre='Estructuras de Datos')
        self.assertIn('CS999', str(curso))
        self.assertIn('Estructuras de Datos', str(curso))


class MatriculaModelTests(TestCase):

    def test_confirmar_cambia_estado_y_fija_fecha_confirmacion(self):
        matricula = crear_matricula(estado='carrito')
        self.assertIsNone(matricula.fecha_confirmacion)

        matricula.confirmar()

        self.assertEqual(matricula.estado_id, 'confirmada')
        self.assertTrue(matricula.activa)
        self.assertIsNotNone(matricula.fecha_confirmacion)

    def test_retirar_desactiva_y_registra_motivo(self):
        matricula = crear_matricula(estado='confirmada', activa=True)

        matricula.retirar(motivo='justificada')

        self.assertEqual(matricula.estado_id, 'retirada')
        self.assertFalse(matricula.activa)
        self.assertEqual(matricula.motivo_retiro, 'justificada')
        self.assertIsNotNone(matricula.fecha_retiro)

    def test_retirar_usa_voluntario_por_defecto(self):
        matricula = crear_matricula(estado='confirmada')
        matricula.retirar()
        self.assertEqual(matricula.motivo_retiro, 'voluntario')

    def test_no_permite_doble_matricula_mismo_curso(self):
        estudiante = crear_usuario('c_est_dup')
        curso = crear_curso(codigo='CS777')
        crear_matricula(estudiante=estudiante, curso=curso)

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                crear_matricula(estudiante=estudiante, curso=curso)

    def test_get_estado_display_devuelve_nombre_legible(self):
        matricula = crear_matricula(estado='carrito')
        self.assertEqual(matricula.get_estado_display(), 'En carrito')
