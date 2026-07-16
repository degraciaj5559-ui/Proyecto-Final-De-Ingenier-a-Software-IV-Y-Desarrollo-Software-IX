"""
PRUEBAS UNITARIAS — app usuarios

Verifican, de forma aislada, el comportamiento del modelo Usuario y su
catálogo Rol: helpers is_estudiante/is_docente/is_administrador,
get_rol_display y get_facultad.
"""
from django.test import TestCase

from tests.factories import crear_usuario, crear_carrera


class UsuarioModelTests(TestCase):

    def test_is_estudiante_true_para_rol_estudiante(self):
        user = crear_usuario('u_estudiante', rol='estudiante')
        self.assertTrue(user.is_estudiante())
        self.assertFalse(user.is_docente())
        self.assertFalse(user.is_administrador())

    def test_is_docente_true_para_rol_docente(self):
        user = crear_usuario('u_docente', rol='docente')
        self.assertTrue(user.is_docente())
        self.assertFalse(user.is_estudiante())

    def test_is_administrador_true_para_rol_administrador(self):
        user = crear_usuario('u_admin', rol='administrador')
        self.assertTrue(user.is_administrador())

    def test_get_rol_display_devuelve_nombre_legible(self):
        user = crear_usuario('u_display', rol='docente')
        self.assertEqual(user.get_rol_display(), 'Docente')

    def test_str_incluye_nombre_completo_y_rol(self):
        user = crear_usuario('u_str', rol='estudiante', first_name='Ana', last_name='Pérez')
        self.assertIn('Ana Pérez', str(user))
        self.assertIn('Estudiante', str(user))

    def test_get_facultad_sin_carrera_es_none(self):
        user = crear_usuario('u_sin_carrera', rol='estudiante')
        self.assertIsNone(user.get_facultad())

    def test_get_facultad_deriva_de_carrera(self):
        carrera = crear_carrera()
        user = crear_usuario('u_con_carrera', rol='estudiante', carrera=carrera)
        self.assertEqual(user.get_facultad(), carrera.facultad)

    def test_password_queda_hasheado_no_en_texto_plano(self):
        user = crear_usuario('u_password')
        self.assertNotEqual(user.password, 'ClaveSegura123')
        self.assertTrue(user.check_password('ClaveSegura123'))
