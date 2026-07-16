from behave import given, when, then
from django.urls import reverse

from tests.factories import crear_usuario


@given('un estudiante registrado con usuario "{username}" y contraseña "{password}"')
def step_crear_estudiante(context, username, password):
    context.usuario = crear_usuario(username, rol='estudiante')
    context.usuario.set_password(password)
    context.usuario.save()


@when('el usuario "{username}" inicia sesión con contraseña "{password}"')
def step_login(context, username, password):
    context.login_response = context.client.post(reverse('login'), {
        'username': username, 'password': password,
    })


@then('el inicio de sesión es exitoso')
def step_login_exitoso(context):
    assert context.login_response.status_code == 302, (
        f"Se esperaba redirección (302) tras login exitoso, se obtuvo {context.login_response.status_code}"
    )
    assert context.login_response.url == reverse('dashboard')


@then('puede acceder al panel principal')
def step_accede_dashboard(context):
    response = context.client.get(reverse('dashboard'))
    assert response.status_code == 200


@then('el inicio de sesión falla')
def step_login_falla(context):
    assert context.login_response.status_code == 200
    assert not context.login_response.wsgi_request.user.is_authenticated


@when('un visitante intenta acceder al panel principal sin iniciar sesión')
def step_visitante_dashboard(context):
    context.response = context.client.get(reverse('dashboard'))


@then('el sistema lo redirige a la página de inicio de sesión')
def step_redirige_a_login(context):
    assert context.response.status_code == 302
    assert reverse('login') in context.response.url
