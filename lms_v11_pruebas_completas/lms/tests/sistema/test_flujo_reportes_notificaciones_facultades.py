"""
PRUEBAS DE SISTEMA — reportes, notificaciones y facultades

Recorren, vía cliente HTTP, los reportes de rendimiento por rol
(estudiante/docente/administrador), el ciclo de vida de una
notificación (listar → marcar leída → eliminar) y la navegación
pública del catálogo de facultades y su plan de estudios.
"""
from django.test import TestCase
from django.urls import reverse

from evaluaciones.models import Calificacion
from facultades.models import Facultad
from notificaciones.models import Notificacion
from tests.factories import (
    crear_curso, crear_evaluacion, crear_facultad, crear_matricula, crear_usuario,
)


class FlujoReportesSistemaTests(TestCase):

    def setUp(self):
        self.docente = crear_usuario('sys_rep_doc', rol='docente')
        self.estudiante = crear_usuario('sys_rep_est', rol='estudiante')
        self.curso = crear_curso(codigo='SYSR01', docente=self.docente)
        crear_matricula(estudiante=self.estudiante, curso=self.curso, estado='confirmada', activa=True)
        self.evaluacion = crear_evaluacion(curso=self.curso, titulo='Parcial 1')
        Calificacion.objects.create(evaluacion=self.evaluacion, estudiante=self.estudiante, nota=75)

    def test_reporte_estudiante_muestra_su_promedio(self):
        self.client.login(username='sys_rep_est', password='ClaveSegura123')
        response = self.client.get(reverse('reporte_rendimiento'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['promedio_general'], 75.0)

    def test_reporte_docente_muestra_estadisticas_de_sus_cursos(self):
        self.client.login(username='sys_rep_doc', password='ClaveSegura123')
        response = self.client.get(reverse('reporte_rendimiento'))
        self.assertEqual(response.status_code, 200)
        cursos_data = response.context['cursos_data']
        self.assertEqual(len(cursos_data), 1)
        self.assertEqual(cursos_data[0]['total_calificaciones'], 1)

    def test_reporte_administrador_muestra_totales_globales(self):
        admin = crear_usuario('sys_rep_admin', rol='administrador')
        self.client.login(username='sys_rep_admin', password='ClaveSegura123')
        response = self.client.get(reverse('reporte_rendimiento'))
        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(response.context['stats']['total_calificaciones'], 1)

    def test_historial_estudiante_accesible_para_si_mismo(self):
        self.client.login(username='sys_rep_est', password='ClaveSegura123')
        response = self.client.get(reverse('historial_propio'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['estudiante'], self.estudiante)

    def test_reporte_requiere_login(self):
        response = self.client.get(reverse('reporte_rendimiento'))
        self.assertNotEqual(response.status_code, 200)


class FlujoNotificacionesSistemaTests(TestCase):

    def setUp(self):
        self.estudiante = crear_usuario('sys_notif_est', rol='estudiante')
        self.client.login(username='sys_notif_est', password='ClaveSegura123')
        self.notificacion = Notificacion.objects.create(
            usuario=self.estudiante, titulo='Aviso importante', mensaje='Contenido del aviso.'
        )

    def test_lista_notificaciones_marca_como_leidas(self):
        self.assertFalse(self.notificacion.leida)
        response = self.client.get(reverse('lista_notificaciones'))
        self.assertEqual(response.status_code, 200)
        self.notificacion.refresh_from_db()
        self.assertTrue(self.notificacion.leida)

    def test_no_leidas_json_reporta_el_total_correcto(self):
        response = self.client.get(reverse('notificaciones_no_leidas_json'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['total'], 1)

    def test_eliminar_notificacion_la_borra(self):
        response = self.client.get(reverse('eliminar_notificacion', args=[self.notificacion.pk]))
        self.assertRedirects(response, reverse('lista_notificaciones'))
        self.assertFalse(Notificacion.objects.filter(pk=self.notificacion.pk).exists())

    def test_no_se_puede_eliminar_notificacion_de_otro_usuario(self):
        otro = crear_usuario('sys_notif_otro', rol='estudiante')
        notif_ajena = Notificacion.objects.create(usuario=otro, titulo='Ajena', mensaje='m')
        response = self.client.get(reverse('eliminar_notificacion', args=[notif_ajena.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Notificacion.objects.filter(pk=notif_ajena.pk).exists())


class FlujoFacultadesSistemaTests(TestCase):

    def setUp(self):
        self.estudiante = crear_usuario('sys_fac_est', rol='estudiante')
        self.client.login(username='sys_fac_est', password='ClaveSegura123')
        self.facultad = crear_facultad(codigo='SYS-FAC', nombre='Facultad de Sistemas')

    def test_lista_facultades_muestra_solo_activas(self):
        inactiva = Facultad.objects.create(codigo='SYS-FAC-INACT', nombre='Inactiva', activa=False)
        response = self.client.get(reverse('lista_facultades'))
        self.assertEqual(response.status_code, 200)
        facultades_mostradas = list(response.context['facultades'])
        self.assertIn(self.facultad, facultades_mostradas)
        self.assertNotIn(inactiva, facultades_mostradas)

    def test_detalle_facultad_accesible(self):
        response = self.client.get(reverse('detalle_facultad', args=[self.facultad.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['facultad'], self.facultad)

    def test_crear_facultad_rechazada_para_no_administrador(self):
        response = self.client.post(reverse('crear_facultad'), {
            'codigo': 'SYS-NUEVA', 'nombre': 'No debería crearse',
        })
        self.assertRedirects(response, reverse('lista_facultades'))
        self.assertFalse(Facultad.objects.filter(codigo='SYS-NUEVA').exists())

    def test_crear_facultad_permitida_para_administrador(self):
        self.client.logout()
        admin = crear_usuario('sys_fac_admin', rol='administrador')
        self.client.login(username='sys_fac_admin', password='ClaveSegura123')
        response = self.client.post(reverse('crear_facultad'), {
            'codigo': 'SYS-NUEVA2', 'nombre': 'Facultad Nueva',
        })
        self.assertRedirects(response, reverse('lista_facultades'))
        self.assertTrue(Facultad.objects.filter(codigo='SYS-NUEVA2').exists())
