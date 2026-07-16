"""
PRUEBAS DE INTEGRACIÓN — aula virtual + evaluaciones + reportes

Verifica que calificar la entrega de una tarea del aula virtual (que
está vinculada a una Evaluación) se refleje automáticamente en
evaluaciones.Calificacion y, de ahí, en el reporte de rendimiento del
estudiante y del docente — tres apps distintas colaborando sobre el
mismo dato sin duplicarlo.
"""
from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from aula_virtual.models import EntregaTarea, Tarea
from evaluaciones.models import Calificacion
from tests.factories import crear_curso, crear_evaluacion, crear_matricula, crear_usuario


class AulaVirtualEvaluacionesReportesIntegrationTests(TestCase):

    def setUp(self):
        self.docente = crear_usuario('int_av_doc', rol='docente')
        self.estudiante = crear_usuario('int_av_est', rol='estudiante')
        self.curso = crear_curso(codigo='INTAV01', docente=self.docente)
        crear_matricula(estudiante=self.estudiante, curso=self.curso, estado='confirmada', activa=True)
        self.evaluacion = crear_evaluacion(curso=self.curso, titulo='Trabajo final', porcentaje='30.00')
        self.tarea = Tarea.objects.create(
            curso=self.curso, titulo='Entrega del trabajo final',
            fecha_entrega=timezone.now() + timedelta(days=2),
            creado_por=self.docente, evaluacion=self.evaluacion,
        )
        self.entrega = EntregaTarea.objects.create(
            tarea=self.tarea, estudiante=self.estudiante, archivo='aula/entregas/trabajo.txt'
        )

    def test_calificar_entrega_crea_calificacion_visible_en_reporte_del_estudiante(self):
        self.entrega.calificar(Decimal('88'), comentario='Muy buen trabajo')

        self.assertTrue(
            Calificacion.objects.filter(evaluacion=self.evaluacion, estudiante=self.estudiante, nota=88).exists()
        )

        self.client.login(username='int_av_est', password='ClaveSegura123')
        response = self.client.get(reverse('reporte_rendimiento'))
        self.assertEqual(response.context['promedio_general'], 88.0)

    def test_calificar_entrega_se_refleja_en_reporte_del_docente(self):
        self.entrega.calificar(Decimal('72'))

        self.client.login(username='int_av_doc', password='ClaveSegura123')
        response = self.client.get(reverse('reporte_rendimiento'))
        cursos_data = response.context['cursos_data']
        self.assertEqual(cursos_data[0]['total_calificaciones'], 1)
        self.assertEqual(cursos_data[0]['promedio'], 72.0)

    def test_calificar_con_rubrica_calcula_nota_como_porcentaje_del_total(self):
        from aula_virtual.models import CriterioRubrica, Rubrica

        rubrica = Rubrica.objects.create(curso=self.curso, nombre='Rúbrica trabajo final', creado_por=self.docente)
        criterio1 = CriterioRubrica.objects.create(rubrica=rubrica, nombre='Contenido', puntos_maximos=Decimal('60'))
        criterio2 = CriterioRubrica.objects.create(rubrica=rubrica, nombre='Presentación', puntos_maximos=Decimal('40'))
        self.tarea.rubrica = rubrica
        self.tarea.save()

        nota_final = self.entrega.calificar_con_rubrica({
            criterio1.id: Decimal('45'), criterio2.id: Decimal('35'),
        })

        self.assertEqual(nota_final, 80.0)
        self.assertTrue(
            Calificacion.objects.filter(evaluacion=self.evaluacion, estudiante=self.estudiante, nota=80).exists()
        )
