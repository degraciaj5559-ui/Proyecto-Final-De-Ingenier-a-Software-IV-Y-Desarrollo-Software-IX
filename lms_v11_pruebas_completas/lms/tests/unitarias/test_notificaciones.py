"""
PRUEBAS UNITARIAS — app notificaciones

Cubren Notificacion y su catálogo TipoNotificacion (FK normalizada a
3FN, antes era un CharField con choices fijos).
"""
from django.test import TestCase

from notificaciones.models import Notificacion, TipoNotificacion
from tests.factories import crear_usuario


class NotificacionModelTests(TestCase):

    def setUp(self):
        self.usuario = crear_usuario('notif_user')

    def test_str_incluye_username_y_titulo(self):
        notif = Notificacion.objects.create(
            usuario=self.usuario, titulo='Bienvenido', mensaje='Tu cuenta fue creada.'
        )
        self.assertIn(self.usuario.username, str(notif))
        self.assertIn('Bienvenido', str(notif))

    def test_tipo_por_defecto_es_info(self):
        notif = Notificacion.objects.create(
            usuario=self.usuario, titulo='Aviso', mensaje='Mensaje de prueba.'
        )
        self.assertEqual(notif.tipo_id, 'info')

    def test_leida_por_defecto_es_false(self):
        notif = Notificacion.objects.create(
            usuario=self.usuario, titulo='Aviso', mensaje='Mensaje de prueba.'
        )
        self.assertFalse(notif.leida)

    def test_get_tipo_display_devuelve_nombre_del_catalogo(self):
        tipo = TipoNotificacion.objects.get(codigo='info')
        notif = Notificacion.objects.create(
            usuario=self.usuario, titulo='Aviso', mensaje='Mensaje.', tipo=tipo
        )
        self.assertEqual(notif.get_tipo_display(), tipo.nombre)

    def test_orden_por_fecha_creacion_descendente(self):
        primera = Notificacion.objects.create(usuario=self.usuario, titulo='Primera', mensaje='m1')
        segunda = Notificacion.objects.create(usuario=self.usuario, titulo='Segunda', mensaje='m2')
        notificaciones = list(Notificacion.objects.filter(usuario=self.usuario))
        self.assertEqual(notificaciones[0].pk, segunda.pk)
        self.assertEqual(notificaciones[1].pk, primera.pk)
