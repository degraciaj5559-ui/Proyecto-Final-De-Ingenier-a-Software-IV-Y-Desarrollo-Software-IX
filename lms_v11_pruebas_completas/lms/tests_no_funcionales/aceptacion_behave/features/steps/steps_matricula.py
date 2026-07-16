from behave import given, when, then
from django.urls import reverse

from cursos.models import Curso, Matricula
from notificaciones.models import Notificacion
from tests.factories import crear_curso, crear_usuario


@given('un curso "{nombre}" con {cupos:d} cupos disponibles')
def step_crear_curso(context, nombre, cupos):
    context.curso = crear_curso(
        codigo=f'BDD-{abs(hash(nombre)) % 10000}', nombre=nombre, cupo_maximo=cupos,
    )


@given('el usuario "{username}" inicia sesión con contraseña "{password}"')
def step_login_given(context, username, password):
    ok = context.client.login(username=username, password=password)
    assert ok, f"No se pudo iniciar sesión con {username}"


@given('el estudiante ya está matriculado en el curso "{nombre}"')
def step_ya_matriculado(context, nombre):
    Matricula.objects.create(estudiante=context.usuario, curso=context.curso, activa=True)


@when('el estudiante se matricula en el curso "{nombre}"')
def step_matricularse(context, nombre):
    context.response = context.client.get(reverse('matricular', args=[context.curso.pk]))


@when('el estudiante cancela su matrícula en el curso "{nombre}"')
def step_cancelar(context, nombre):
    matricula = Matricula.objects.get(estudiante=context.usuario, curso=context.curso)
    context.response = context.client.get(reverse('cancelar_matricula', args=[matricula.pk]))


@then('la matrícula queda registrada correctamente')
def step_matricula_registrada(context):
    existe = Matricula.objects.filter(
        estudiante=context.usuario, curso=context.curso, activa=True
    ).exists()
    assert existe, "La matrícula no quedó registrada"


@then('el estudiante recibe una notificación de matrícula exitosa')
def step_notificacion_exitosa(context):
    existe = Notificacion.objects.filter(
        usuario=context.usuario, titulo='Matrícula exitosa'
    ).exists()
    assert existe, "No se generó la notificación de matrícula exitosa"


@then('la matrícula no se registra')
def step_matricula_no_registrada(context):
    existe = Matricula.objects.filter(estudiante=context.usuario, curso=context.curso).exists()
    assert not existe, "La matrícula se registró pero no debía (sin cupos)"


@then('la matrícula queda inactiva')
def step_matricula_inactiva(context):
    matricula = Matricula.objects.get(estudiante=context.usuario, curso=context.curso)
    assert matricula.activa is False, "La matrícula debía quedar inactiva tras cancelarse"
