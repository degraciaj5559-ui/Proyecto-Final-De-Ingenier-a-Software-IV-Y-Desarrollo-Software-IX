"""
PRUEBAS DE SISTEMA — flujo de matrícula desde la interfaz (views de cursos)

Recorren el sistema de punta a punta: un estudiante ve la lista de
cursos, se matricula, recibe una notificación y luego cancela su
matrícula, todo a través del cliente HTTP (igual que un navegador real).
"""
from django.test import TestCase
from django.urls import reverse

from cursos.models import Matricula
from notificaciones.models import Notificacion
from tests.factories import crear_curso, crear_usuario


class FlujoMatriculaDesdeInterfazTests(TestCase):

    def setUp(self):
        self.estudiante = crear_usuario('sys_matricula_est', rol='estudiante')
        self.curso = crear_curso(codigo='SYSM01', nombre='Curso Sistema Matrícula', cupo_maximo=1)
        self.client.login(username='sys_matricula_est', password='ClaveSegura123')

    def test_lista_cursos_accesible_para_estudiante(self):
        response = self.client.get(reverse('lista_cursos'))
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.curso, response.context['cursos'])

    def test_matricularse_crea_matricula_y_notificacion(self):
        response = self.client.get(reverse('matricular', args=[self.curso.pk]))

        self.assertRedirects(response, reverse('detalle_curso', kwargs={'pk': self.curso.pk}))
        self.assertTrue(
            Matricula.objects.filter(estudiante=self.estudiante, curso=self.curso, activa=True).exists()
        )
        self.assertTrue(
            Notificacion.objects.filter(usuario=self.estudiante, titulo='Matrícula exitosa').exists()
        )

    def test_matricularse_dos_veces_no_duplica_matricula(self):
        self.client.get(reverse('matricular', args=[self.curso.pk]))
        self.client.get(reverse('matricular', args=[self.curso.pk]))

        total = Matricula.objects.filter(estudiante=self.estudiante, curso=self.curso).count()
        self.assertEqual(total, 1)

    def test_no_se_puede_matricular_sin_cupos_disponibles(self):
        otro_estudiante = crear_usuario('sys_matricula_est2', rol='estudiante')
        Matricula.objects.create(estudiante=otro_estudiante, curso=self.curso, activa=True)

        # El curso ya no tiene cupos (cupo_maximo=1); un segundo estudiante no debe poder matricularse.
        self.client.get(reverse('matricular', args=[self.curso.pk]))

        self.assertFalse(
            Matricula.objects.filter(estudiante=self.estudiante, curso=self.curso).exists()
        )

    def test_docente_no_puede_matricularse_como_estudiante(self):
        self.client.logout()
        docente = crear_usuario('sys_matricula_doc', rol='docente')
        self.client.login(username='sys_matricula_doc', password='ClaveSegura123')

        self.client.get(reverse('matricular', args=[self.curso.pk]))

        self.assertFalse(Matricula.objects.filter(estudiante=docente, curso=self.curso).exists())

    def test_cancelar_matricula_la_desactiva(self):
        matricula = Matricula.objects.create(estudiante=self.estudiante, curso=self.curso, activa=True)

        response = self.client.get(reverse('cancelar_matricula', args=[matricula.pk]))

        self.assertRedirects(response, reverse('lista_cursos'))
        matricula.refresh_from_db()
        self.assertFalse(matricula.activa)

    def test_mis_cursos_solo_muestra_matriculas_activas(self):
        Matricula.objects.create(estudiante=self.estudiante, curso=self.curso, activa=True)
        curso_2 = crear_curso(codigo='SYSM02')
        Matricula.objects.create(estudiante=self.estudiante, curso=curso_2, activa=False)

        response = self.client.get(reverse('mis_cursos'))

        matriculas_mostradas = list(response.context['matriculas'])
        self.assertEqual(len(matriculas_mostradas), 1)
        self.assertEqual(matriculas_mostradas[0].curso, self.curso)
