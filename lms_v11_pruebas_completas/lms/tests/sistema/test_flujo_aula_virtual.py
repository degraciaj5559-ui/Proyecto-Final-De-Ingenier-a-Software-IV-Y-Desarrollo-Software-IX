"""
PRUEBAS DE SISTEMA — aula virtual (temas, tareas y foros) vía HTTP

Recorren, con el cliente de pruebas de Django, el acceso al aula
virtual de un curso según el rol del usuario, la creación de un tema
por el docente y la entrega de una tarea por un estudiante matriculado.
"""
from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from aula_virtual.models import EntregaTarea, Tarea, Tema
from tests.factories import crear_curso, crear_matricula, crear_usuario


class FlujoAulaVirtualSistemaTests(TestCase):

    def setUp(self):
        self.docente = crear_usuario('sys_aula_doc', rol='docente')
        self.estudiante = crear_usuario('sys_aula_est', rol='estudiante')
        self.otro_estudiante = crear_usuario('sys_aula_otro', rol='estudiante')
        self.curso = crear_curso(codigo='SYSAV01', docente=self.docente)
        crear_matricula(estudiante=self.estudiante, curso=self.curso, estado='confirmada', activa=True)

    def test_estudiante_matriculado_puede_ver_el_aula(self):
        self.client.login(username='sys_aula_est', password='ClaveSegura123')
        response = self.client.get(reverse('aula_curso', args=[self.curso.pk]))
        self.assertEqual(response.status_code, 200)

    def test_estudiante_no_matriculado_no_puede_ver_el_aula(self):
        self.client.login(username='sys_aula_otro', password='ClaveSegura123')
        response = self.client.get(reverse('aula_curso', args=[self.curso.pk]))
        self.assertRedirects(response, reverse('lista_cursos'))

    def test_docente_del_curso_puede_crear_un_tema(self):
        self.client.login(username='sys_aula_doc', password='ClaveSegura123')
        response = self.client.post(reverse('crear_tema', args=[self.curso.pk]), {
            'titulo': 'Semana 1: Introducción', 'descripcion': '', 'orden': 0,
        })
        self.assertRedirects(response, reverse('aula_curso', args=[self.curso.pk]))
        self.assertTrue(Tema.objects.filter(curso=self.curso, titulo='Semana 1: Introducción').exists())

    def test_estudiante_no_puede_crear_un_tema(self):
        self.client.login(username='sys_aula_est', password='ClaveSegura123')
        response = self.client.post(reverse('crear_tema', args=[self.curso.pk]), {
            'titulo': 'No debería crearse', 'descripcion': '', 'orden': 0,
        })
        self.assertRedirects(response, reverse('aula_curso', args=[self.curso.pk]))
        self.assertFalse(Tema.objects.filter(curso=self.curso, titulo='No debería crearse').exists())

    def test_estudiante_puede_entregar_una_tarea(self):
        tarea = Tarea.objects.create(
            curso=self.curso, titulo='Ensayo', fecha_entrega=timezone.now() + timedelta(days=5),
            creado_por=self.docente,
        )
        self.client.login(username='sys_aula_est', password='ClaveSegura123')
        archivo = SimpleUploadedFile('ensayo.txt', b'contenido de prueba')
        response = self.client.post(reverse('detalle_tarea', args=[tarea.pk]), {
            'archivo': archivo, 'comentario_estudiante': 'Mi entrega', 'entregar': '1',
        })
        self.assertEqual(
            EntregaTarea.objects.filter(tarea=tarea, estudiante=self.estudiante).count(), 1
        )
