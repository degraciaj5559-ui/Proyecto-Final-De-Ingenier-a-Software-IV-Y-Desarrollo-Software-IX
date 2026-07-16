"""
PRUEBAS DE REGRESIÓN — reportes y notificaciones

Protegen casos límite ya resueltos:
- El reporte de rendimiento de un estudiante/docente sin calificaciones
  no debe fallar con una división por cero ni un promedio None; debe
  mostrar 0.
- El catálogo TipoNotificacion es una FK con on_delete=PROTECT: no debe
  poder borrarse un tipo que todavía tiene notificaciones asociadas,
  para no dejar registros huérfanos (parte del mismo refactor a 3FN
  que ya protege Rol/Turno/DiaSemana/TipoEvaluacion).
"""
from django.db.models import ProtectedError
from django.test import TestCase
from django.urls import reverse

from notificaciones.models import Notificacion, TipoNotificacion
from tests.factories import crear_curso, crear_usuario


class RegresionReporteSinCalificacionesTests(TestCase):

    def test_reporte_estudiante_sin_calificaciones_muestra_cero_no_error(self):
        estudiante = crear_usuario('reg_rep_est', rol='estudiante')
        self.client.login(username='reg_rep_est', password='ClaveSegura123')

        response = self.client.get(reverse('reporte_rendimiento'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['promedio_general'], 0)

    def test_reporte_docente_sin_cursos_no_falla(self):
        docente = crear_usuario('reg_rep_doc', rol='docente')
        self.client.login(username='reg_rep_doc', password='ClaveSegura123')

        response = self.client.get(reverse('reporte_rendimiento'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['cursos_data'], [])


class RegresionTipoNotificacionProtegidoTests(TestCase):

    def test_no_se_puede_borrar_un_tipo_de_notificacion_en_uso(self):
        usuario = crear_usuario('reg_notif_user', rol='estudiante')
        tipo = TipoNotificacion.objects.get(codigo='info')
        Notificacion.objects.create(usuario=usuario, titulo='Aviso', mensaje='m', tipo=tipo)

        with self.assertRaises(ProtectedError):
            tipo.delete()
