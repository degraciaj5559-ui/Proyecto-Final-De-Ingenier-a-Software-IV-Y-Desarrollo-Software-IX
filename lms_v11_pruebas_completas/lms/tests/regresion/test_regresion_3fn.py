"""
PRUEBAS DE REGRESIÓN

Protegen comportamientos que ya se implementaron y que un cambio futuro
podría romper sin darse cuenta, en particular los puntos señalados en
NORMALIZACION_3FN.md: los CharField con choices se reemplazaron por FK a
catálogos (Rol, Turno, DiaSemana, TipoEvaluacion, TipoNotificacion), y el
código tuvo que seguir funcionando igual comparando contra '<campo>_id'
en vez del valor de texto plano.
"""
from datetime import time

from django.test import TestCase
from django.urls import reverse

from academico.models import Anio, HorarioDia
from cursos.models import Curso
from evaluaciones.models import Evaluacion
from notificaciones.models import Notificacion
from tests.factories import crear_curso, crear_evaluacion, crear_usuario, crear_carrera


class RegresionFiltrosPorCodigoTests(TestCase):
    """El código histórico filtraba por 'rol=' con un string plano (ej.
    Usuario.objects.filter(rol='docente')). Tras el cambio a FK, ese
    filtro debe seguir funcionando exactamente igual (Django resuelve
    'rol=<codigo>' contra la PK del catálogo)."""

    def test_filtrar_usuarios_por_rol_string_plano_sigue_funcionando(self):
        crear_usuario('reg_doc1', rol='docente')
        crear_usuario('reg_est1', rol='estudiante')

        from django.contrib.auth import get_user_model
        Usuario = get_user_model()

        docentes = Usuario.objects.filter(rol='docente')
        self.assertEqual(docentes.count(), 1)
        self.assertEqual(docentes.first().username, 'reg_doc1')

    def test_limit_choices_to_rol_docente_en_curso_no_rompe_creacion(self):
        docente = crear_usuario('reg_doc2', rol='docente')
        curso = crear_curso(codigo='REG101', docente=docente)
        self.assertEqual(curso.docente, docente)


class RegresionGetDisplayCompatibilidadTests(TestCase):
    """Los métodos get_<campo>_display() se definieron a mano tras pasar
    de CharField+choices a FK; deben seguir devolviendo el nombre legible
    exactamente como antes."""

    def test_usuario_get_rol_display(self):
        user = crear_usuario('reg_disp1', rol='administrador')
        self.assertEqual(user.get_rol_display(), 'Administrador')

    def test_evaluacion_get_tipo_display(self):
        evaluacion = crear_evaluacion(tipo='proyecto')
        self.assertEqual(evaluacion.get_tipo_display(), 'Proyecto')

    def test_horario_get_dia_display(self):
        carrera = crear_carrera()
        curso = crear_curso(codigo='REG102')
        horario = HorarioDia.objects.create(
            curso=curso, dia_id='miercoles', hora_inicio=time(7, 0), hora_fin=time(8, 30)
        )
        self.assertEqual(horario.get_dia_display(), 'Miércoles')


class RegresionNotificacionTipoIdTests(TestCase):
    """cursos/views.py crea Notificacion(tipo_id='info'/'success') tras el
    refactor a FK; una regresión típica sería volver a pasar tipo='info'
    (string) y romper la creación. Se prueba el flujo real de la vista."""

    def test_matricularse_crea_notificacion_con_tipo_info_valido(self):
        estudiante = crear_usuario('reg_notif', rol='estudiante')
        curso = crear_curso(codigo='REG201')
        self.client.login(username='reg_notif', password='ClaveSegura123')

        self.client.get(reverse('matricular', args=[curso.pk]))

        notificacion = Notificacion.objects.get(usuario=estudiante)
        self.assertEqual(notificacion.tipo_id, 'info')
        self.assertEqual(notificacion.tipo.nombre, 'Información')


class RegresionCupoYUnicidadTests(TestCase):
    """Casos límite de negocio que ya se corrigieron una vez y no deben
    volver a fallar: cupo exacto al límite y unicidad estudiante+curso."""

    def test_matricula_exactamente_en_el_limite_de_cupo_es_valida(self):
        curso = crear_curso(codigo='REG301', cupo_maximo=1)
        estudiante = crear_usuario('reg_cupo1', rol='estudiante')
        self.client.login(username='reg_cupo1', password='ClaveSegura123')

        response = self.client.get(reverse('matricular', args=[curso.pk]))

        self.assertEqual(curso.estudiantes_inscritos(), 1)
        self.assertEqual(curso.cupos_disponibles(), 0)
        self.assertRedirects(response, reverse('detalle_curso', kwargs={'pk': curso.pk}))

    def test_asignatura_codigo_unico_por_carrera_no_bloquea_carreras_distintas(self):
        carrera1 = crear_carrera(codigo='REGC1', nombre='Carrera Reg 1')
        carrera2 = crear_carrera(codigo='REGC2', nombre='Carrera Reg 2')
        anio = Anio.objects.get_or_create(numero=1)[0]

        from academico.models import Asignatura
        Asignatura.objects.create(codigo='REGA1', nombre='Asignatura', carrera=carrera1, anio=anio)
        # No debe lanzar IntegrityError: mismo código, carrera distinta.
        asignatura2 = Asignatura.objects.create(codigo='REGA1', nombre='Asignatura', carrera=carrera2, anio=anio)
        self.assertEqual(asignatura2.codigo, 'REGA1')
