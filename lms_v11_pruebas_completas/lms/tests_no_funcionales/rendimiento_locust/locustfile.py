"""
PRUEBAS NO FUNCIONALES — Rendimiento / carga con Locust

Simula usuarios concurrentes navegando el LMS: inicio de sesión, ver
lista de cursos, ver dashboard, ver detalle de curso y matricularse.
Cada "usuario virtual" hace login una sola vez y luego repite tareas
típicas con distinta frecuencia (weight), como haría un usuario real.

CÓMO EJECUTARLO (requiere el servidor Django corriendo aparte):

    # Terminal 1: levantar el servidor apuntando a la base de datos de prueba
    python manage.py migrate --settings=lms_universitario.settings_test
    python manage.py loaddata ... (o crear datos con el script de abajo)
    python manage.py runserver --settings=lms_universitario.settings_test

    # Terminal 2: ejecutar Locust contra ese servidor
    cd tests_no_funcionales/rendimiento_locust
    locust -f locustfile.py --host=http://127.0.0.1:8000

Luego abrir http://localhost:8089 para configurar cantidad de usuarios
y arrancar la prueba desde la interfaz web de Locust, o correrlo en
modo headless, por ejemplo:

    locust -f locustfile.py --host=http://127.0.0.1:8000 \
        --headless -u 20 -r 5 --run-time 1m --csv=resultados

Antes de correr la prueba de carga, usar
`preparar_datos_locust.py` (en esta misma carpeta) para crear el
usuario y el curso de prueba que este locustfile espera encontrar.
"""
import random

from locust import HttpUser, task, between


class EstudianteLMS(HttpUser):
    """Usuario virtual que representa a un estudiante navegando el LMS."""
    wait_time = between(1, 3)

    def on_start(self):
        """Se ejecuta una vez por usuario virtual: inicia sesión."""
        response = self.client.get('/usuarios/login/')
        csrftoken = response.cookies.get('csrftoken')
        self.client.post('/usuarios/login/', data={
            'username': 'locust_estudiante',
            'password': 'ClaveSegura123',
            'csrfmiddlewaretoken': csrftoken,
        }, headers={'Referer': self.client.base_url + '/usuarios/login/'})

    @task(5)
    def ver_lista_cursos(self):
        self.client.get('/cursos/', name='/cursos/ (lista)')

    @task(4)
    def ver_dashboard(self):
        self.client.get('/dashboard/', name='/dashboard/')

    @task(3)
    def ver_detalle_curso(self):
        curso_id = random.choice([1, 2, 3])
        self.client.get(f'/cursos/{curso_id}/', name='/cursos/[id]/ (detalle)')

    @task(2)
    def ver_mis_cursos(self):
        self.client.get('/cursos/mis-cursos/', name='/cursos/mis-cursos/')

    @task(1)
    def ver_notificaciones(self):
        self.client.get('/notificaciones/', name='/notificaciones/')


class AdministradorLMS(HttpUser):
    """Usuario virtual que representa a un administrador con tráfico
    más pesado (listados grandes, reportes)."""
    wait_time = between(2, 5)
    weight = 1  # Proporcionalmente menos administradores que estudiantes.

    def on_start(self):
        response = self.client.get('/usuarios/login/')
        csrftoken = response.cookies.get('csrftoken')
        self.client.post('/usuarios/login/', data={
            'username': 'locust_admin',
            'password': 'ClaveSegura123',
            'csrfmiddlewaretoken': csrftoken,
        }, headers={'Referer': self.client.base_url + '/usuarios/login/'})

    @task(3)
    def ver_lista_usuarios(self):
        self.client.get('/usuarios/lista/', name='/usuarios/lista/')

    @task(3)
    def ver_lista_cursos(self):
        self.client.get('/cursos/', name='/cursos/ (lista, admin)')

    @task(2)
    def ver_reportes(self):
        self.client.get('/reportes/rendimiento/', name='/reportes/rendimiento/')

    @task(1)
    def ver_dashboard(self):
        self.client.get('/dashboard/', name='/dashboard/ (admin)')
