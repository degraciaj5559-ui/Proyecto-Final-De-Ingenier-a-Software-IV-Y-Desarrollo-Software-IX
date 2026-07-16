"""
PRUEBAS UNITARIAS — matricula_utp/services.py

Estas son las reglas de negocio más sensibles del sistema (recargo por
mora, choque de horario, prerrequisitos, ventana de matrícula), por lo
que se prueban de forma aislada y exhaustiva.
"""
from datetime import date, time, timedelta
from decimal import Decimal

from django.test import TestCase

from academico.models import Asignatura, Anio, HorarioDia
from matricula_utp import services
from tests.factories import crear_carrera, crear_curso, crear_periodo, crear_usuario


class CalcularRecargoTests(TestCase):

    def setUp(self):
        self.periodo = crear_periodo(
            fecha_fin_matricula=date(2026, 3, 1),
            dias_recargo_50=7,
            dias_recargo_100=15,
        )

    def test_sin_mora_dentro_de_ventana_es_cero(self):
        recargo = services.calcular_recargo(self.periodo, fecha=date(2026, 3, 1))
        self.assertEqual(recargo, Decimal('0'))

    def test_antes_del_cierre_es_cero(self):
        recargo = services.calcular_recargo(self.periodo, fecha=date(2026, 2, 20))
        self.assertEqual(recargo, Decimal('0'))

    def test_un_dia_tarde_es_50_por_ciento(self):
        recargo = services.calcular_recargo(self.periodo, fecha=date(2026, 3, 2))
        self.assertEqual(recargo, Decimal('50'))

    def test_limite_superior_recargo_50_dia_7(self):
        recargo = services.calcular_recargo(self.periodo, fecha=date(2026, 3, 8))
        self.assertEqual(recargo, Decimal('50'))

    def test_dia_8_pasa_a_100_por_ciento(self):
        recargo = services.calcular_recargo(self.periodo, fecha=date(2026, 3, 9))
        self.assertEqual(recargo, Decimal('100'))

    def test_limite_superior_recargo_100_dia_15(self):
        recargo = services.calcular_recargo(self.periodo, fecha=date(2026, 3, 16))
        self.assertEqual(recargo, Decimal('100'))

    def test_fuera_de_plazo_devuelve_none(self):
        recargo = services.calcular_recargo(self.periodo, fecha=date(2026, 3, 17))
        self.assertIsNone(recargo)

    def test_sin_fecha_fin_matricula_definida_es_cero(self):
        periodo_sin_ventana = crear_periodo(nombre='Sin ventana', fecha_fin_matricula=None)
        recargo = services.calcular_recargo(periodo_sin_ventana, fecha=date(2026, 5, 5))
        self.assertEqual(recargo, Decimal('0'))


class HayChoqueHorarioTests(TestCase):

    def setUp(self):
        self.periodo = crear_periodo()
        self.estudiante = crear_usuario('choque_est')
        self.curso_a = crear_curso(codigo='CHA', periodo=self.periodo)
        self.curso_b = crear_curso(codigo='CHB', periodo=self.periodo)
        HorarioDia.objects.create(
            curso=self.curso_a, dia_id='lunes',
            hora_inicio=time(8, 0), hora_fin=time(10, 0),
        )
        from tests.factories import crear_matricula
        crear_matricula(estudiante=self.estudiante, curso=self.curso_a, estado='carrito')

    def test_detecta_choque_de_horario_mismo_dia_solapado(self):
        HorarioDia.objects.create(
            curso=self.curso_b, dia_id='lunes',
            hora_inicio=time(9, 0), hora_fin=time(11, 0),
        )
        resultado = services.hay_choque_horario(self.estudiante, self.curso_b)
        self.assertEqual(resultado, self.curso_a)

    def test_sin_choque_si_no_se_solapan_horas(self):
        HorarioDia.objects.create(
            curso=self.curso_b, dia_id='lunes',
            hora_inicio=time(10, 0), hora_fin=time(12, 0),
        )
        resultado = services.hay_choque_horario(self.estudiante, self.curso_b)
        self.assertIsNone(resultado)

    def test_sin_choque_si_es_otro_dia(self):
        HorarioDia.objects.create(
            curso=self.curso_b, dia_id='martes',
            hora_inicio=time(8, 0), hora_fin=time(10, 0),
        )
        resultado = services.hay_choque_horario(self.estudiante, self.curso_b)
        self.assertIsNone(resultado)

    def test_curso_sin_horarios_no_choca(self):
        curso_sin_horario = crear_curso(codigo='CHC', periodo=self.periodo)
        resultado = services.hay_choque_horario(self.estudiante, curso_sin_horario)
        self.assertIsNone(resultado)


class ValidarPrerrequisitosTests(TestCase):

    def setUp(self):
        self.carrera = crear_carrera()
        self.anio = Anio.objects.get_or_create(numero=1)[0]
        self.asig_base = Asignatura.objects.create(
            codigo='MAT101', nombre='Cálculo I', carrera=self.carrera, anio=self.anio
        )
        self.asig_avanzada = Asignatura.objects.create(
            codigo='MAT201', nombre='Cálculo II', carrera=self.carrera, anio=self.anio
        )
        self.asig_avanzada.prerequisitos.add(self.asig_base)

        self.periodo = crear_periodo()
        self.curso_base = crear_curso(codigo='MAT101C', periodo=self.periodo, asignatura=self.asig_base)
        self.curso_avanzado = crear_curso(codigo='MAT201C', periodo=self.periodo, asignatura=self.asig_avanzada)
        self.estudiante = crear_usuario('prereq_est')

    def test_asignatura_sin_prerequisitos_devuelve_lista_vacia(self):
        faltantes = services.validar_prerrequisitos(self.estudiante, self.curso_base)
        self.assertEqual(faltantes, [])

    def test_prerrequisito_no_aprobado_aparece_en_faltantes(self):
        faltantes = services.validar_prerrequisitos(self.estudiante, self.curso_avanzado)
        self.assertEqual(list(faltantes), [self.asig_base])

    def test_prerrequisito_aprobado_no_aparece_en_faltantes(self):
        from tests.factories import crear_matricula, crear_evaluacion
        from evaluaciones.models import Calificacion

        matricula = crear_matricula(estudiante=self.estudiante, curso=self.curso_base, estado='confirmada')
        evaluacion = crear_evaluacion(curso=self.curso_base, porcentaje='100.00')
        Calificacion.objects.create(evaluacion=evaluacion, estudiante=self.estudiante, nota=Decimal('75'))

        faltantes = services.validar_prerrequisitos(self.estudiante, self.curso_avanzado)
        self.assertEqual(faltantes, [])


class VentanaDeCitaOGeneralTests(TestCase):

    def test_permite_matricular_si_ya_abrio_matricula_general(self):
        periodo = crear_periodo(
            fecha_inicio_matricula=date.today() - timedelta(days=1)
        )
        estudiante = crear_usuario('ventana_est')
        self.assertTrue(services.en_ventana_de_cita_o_general(estudiante, periodo))

    def test_no_permite_matricular_si_ventana_general_no_ha_abierto(self):
        periodo = crear_periodo(
            fecha_inicio_matricula=date.today() + timedelta(days=5)
        )
        estudiante = crear_usuario('ventana_est2')
        self.assertFalse(services.en_ventana_de_cita_o_general(estudiante, periodo))
