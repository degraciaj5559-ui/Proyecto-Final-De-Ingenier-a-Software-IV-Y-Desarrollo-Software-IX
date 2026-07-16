"""
PRUEBAS DE SISTEMA — autenticación y dashboard

A diferencia de las unitarias/integración (que trabajan a nivel de
modelos/servicios), estas pruebas usan el cliente HTTP de Django para
recorrer el sistema tal como lo haría un usuario real: petición ->
vista -> template -> respuesta.
"""
from django.test import TestCase
from django.urls import reverse

from tests.factories import crear_usuario, crear_curso, crear_matricula


class FlujoLoginLogoutSistemaTests(TestCase):

    def setUp(self):
        self.password = 'ClaveSegura123'
        self.usuario = crear_usuario('sistema_login', rol='estudiante')

    def test_pagina_login_carga_correctamente(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)

    def test_login_exitoso_redirige_a_dashboard(self):
        response = self.client.post(reverse('login'), {
            'username': 'sistema_login', 'password': self.password,
        })
        self.assertRedirects(response, reverse('dashboard'))

    def test_login_fallido_no_autentica(self):
        response = self.client.post(reverse('login'), {
            'username': 'sistema_login', 'password': 'clave-incorrecta',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_dashboard_requiere_login(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_dashboard_accesible_tras_login(self):
        self.client.login(username='sistema_login', password=self.password)
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_logout_cierra_sesion(self):
        self.client.login(username='sistema_login', password=self.password)
        self.client.get(reverse('logout'))
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)


class FlujoRegistroSistemaTests(TestCase):

    def test_registro_crea_usuario_y_autentica_automaticamente(self):
        response = self.client.post(reverse('registro'), {
            'username': 'nuevo_estudiante',
            'first_name': 'Carla',
            'last_name': 'Gómez',
            'email': 'carla@example.com',
            'password1': 'UnaClaveSegura123',
            'password2': 'UnaClaveSegura123',
            'rol': 'estudiante',
        })
        self.assertRedirects(response, reverse('dashboard'))

        from django.contrib.auth import get_user_model
        Usuario = get_user_model()
        self.assertTrue(Usuario.objects.filter(username='nuevo_estudiante').exists())

    def test_registro_con_passwords_distintos_no_crea_usuario(self):
        from django.contrib.auth import get_user_model
        Usuario = get_user_model()
        self.client.post(reverse('registro'), {
            'username': 'usuario_fallido',
            'first_name': 'X', 'last_name': 'Y', 'email': 'x@example.com',
            'password1': 'Clave123456', 'password2': 'OtraClave987',
            'rol': 'estudiante',
        })
        self.assertFalse(Usuario.objects.filter(username='usuario_fallido').exists())


class FlujoDashboardPorRolSistemaTests(TestCase):
    """El dashboard muestra contenido distinto según el rol autenticado;
    se verifica el flujo completo de extremo a extremo para cada rol."""

    def test_dashboard_estudiante_muestra_sus_cursos(self):
        estudiante = crear_usuario('sistema_estudiante', rol='estudiante')
        curso = crear_curso(codigo='SYS101', nombre='Curso Sistema')
        crear_matricula(estudiante=estudiante, curso=curso, estado='confirmada', activa=True)

        self.client.login(username='sistema_estudiante', password='ClaveSegura123')
        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_cursos'], 1)

    def test_dashboard_docente_muestra_sus_cursos(self):
        docente = crear_usuario('sistema_docente', rol='docente')
        crear_curso(codigo='SYS201', docente=docente)

        self.client.login(username='sistema_docente', password='ClaveSegura123')
        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_cursos'], 1)

    def test_dashboard_administrador_muestra_totales_globales(self):
        crear_usuario('sistema_admin', rol='administrador')
        crear_curso(codigo='SYS301')

        self.client.login(username='sistema_admin', password='ClaveSegura123')
        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertIn('total_facultades', response.context)
