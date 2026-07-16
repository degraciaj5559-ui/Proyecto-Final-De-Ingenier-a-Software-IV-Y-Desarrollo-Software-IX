"""
PRUEBAS NO FUNCIONALES — Usabilidad / interfaz con Selenium

Verifican, con un navegador real (headless Chrome), que los flujos más
importantes de la interfaz funcionan tal como los usa una persona:
formulario de login visible y usable, mensajes de error visibles,
navegación tras iniciar sesión, y que la página responde en un tiempo
razonable (aspecto de usabilidad: "el sistema no se siente lento").

CÓMO EJECUTARLAS:
    Requieren Google Chrome/Chromium + chromedriver instalados (o que
    Selenium Manager pueda descargarlos automáticamente, lo cual
    necesita acceso a internet). En un entorno con esas dos cosas:

        python manage.py test tests_no_funcionales.usabilidad_selenium \
            --settings=lms_universitario.settings_test

    Si no hay navegador disponible en el entorno (por ejemplo, un
    contenedor CI minimalista sin Chrome), estas pruebas se saltan
    automáticamente (SkipTest) en vez de fallar, dejándolo indicado
    claramente en el resultado.
"""
import time
import unittest

from django.contrib.staticfiles.testing import StaticLiveServerTestCase

from tests.factories import crear_usuario, crear_curso, crear_matricula

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import WebDriverException
    SELENIUM_DISPONIBLE = True
except ImportError:
    SELENIUM_DISPONIBLE = False


def _crear_driver():
    options = Options()
    options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--window-size=1280,900')
    return webdriver.Chrome(options=options)


@unittest.skipUnless(SELENIUM_DISPONIBLE, 'selenium no está instalado')
class UsabilidadLoginTests(StaticLiveServerTestCase):
    """Usabilidad del formulario de inicio de sesión."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        try:
            cls.driver = _crear_driver()
        except WebDriverException as exc:
            raise unittest.SkipTest(
                f'No hay un navegador Chrome/Chromium disponible en este entorno: {exc}'
            )
        cls.driver.implicitly_wait(5)

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, 'driver'):
            cls.driver.quit()
        super().tearDownClass()

    def setUp(self):
        self.password = 'ClaveSegura123'
        self.usuario = crear_usuario('selenium_login', rol='estudiante')

    def test_formulario_de_login_es_visible_y_usable(self):
        self.driver.get(f'{self.live_server_url}/usuarios/login/')

        campo_usuario = self.driver.find_element(By.NAME, 'username')
        campo_password = self.driver.find_element(By.NAME, 'password')
        boton = self.driver.find_element(By.CSS_SELECTOR, 'button[type="submit"], input[type="submit"]')

        self.assertTrue(campo_usuario.is_displayed())
        self.assertTrue(campo_password.is_displayed())
        self.assertTrue(boton.is_displayed())

    def test_login_exitoso_navega_al_dashboard(self):
        self.driver.get(f'{self.live_server_url}/usuarios/login/')
        self.driver.find_element(By.NAME, 'username').send_keys('selenium_login')
        self.driver.find_element(By.NAME, 'password').send_keys(self.password)
        self.driver.find_element(By.CSS_SELECTOR, 'button[type="submit"], input[type="submit"]').click()

        WebDriverWait(self.driver, 5).until(EC.url_contains('/dashboard/'))
        self.assertIn('/dashboard/', self.driver.current_url)

    def test_login_con_credenciales_invalidas_muestra_mensaje_de_error(self):
        self.driver.get(f'{self.live_server_url}/usuarios/login/')
        self.driver.find_element(By.NAME, 'username').send_keys('selenium_login')
        self.driver.find_element(By.NAME, 'password').send_keys('clave-incorrecta')
        self.driver.find_element(By.CSS_SELECTOR, 'button[type="submit"], input[type="submit"]').click()

        # Debe permanecer en login y mostrar algún mensaje visible al usuario,
        # no una pantalla en blanco ni un error 500.
        self.assertIn('/usuarios/login/', self.driver.current_url)
        body_text = self.driver.find_element(By.TAG_NAME, 'body').text.lower()
        self.assertTrue(
            'incorrect' in body_text or 'error' in body_text,
            'No se encontró ningún mensaje de error visible tras un login inválido.'
        )

    def test_tiempo_de_carga_de_login_es_razonable(self):
        inicio = time.time()
        self.driver.get(f'{self.live_server_url}/usuarios/login/')
        self.driver.find_element(By.NAME, 'username')
        duracion = time.time() - inicio
        # Criterio de usabilidad básico: la página debe estar interactiva
        # en menos de 3 segundos en un entorno de prueba local.
        self.assertLess(duracion, 3.0, f'La página de login tardó {duracion:.2f}s en cargar')


@unittest.skipUnless(SELENIUM_DISPONIBLE, 'selenium no está instalado')
class UsabilidadNavegacionCursosTests(StaticLiveServerTestCase):
    """Usabilidad del flujo de ver cursos matriculados como estudiante."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        try:
            cls.driver = _crear_driver()
        except WebDriverException as exc:
            raise unittest.SkipTest(
                f'No hay un navegador Chrome/Chromium disponible en este entorno: {exc}'
            )
        cls.driver.implicitly_wait(5)

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, 'driver'):
            cls.driver.quit()
        super().tearDownClass()

    def _login(self, username, password):
        self.driver.get(f'{self.live_server_url}/usuarios/login/')
        self.driver.find_element(By.NAME, 'username').send_keys(username)
        self.driver.find_element(By.NAME, 'password').send_keys(password)
        self.driver.find_element(By.CSS_SELECTOR, 'button[type="submit"], input[type="submit"]').click()
        WebDriverWait(self.driver, 5).until(EC.url_contains('/dashboard/'))

    def test_curso_matriculado_es_visible_en_mis_cursos(self):
        estudiante = crear_usuario('selenium_cursos', rol='estudiante')
        curso = crear_curso(codigo='SEL101', nombre='Curso Visible Selenium')
        crear_matricula(estudiante=estudiante, curso=curso, estado='confirmada', activa=True)

        self._login('selenium_cursos', 'ClaveSegura123')
        self.driver.get(f'{self.live_server_url}/cursos/mis-cursos/')

        body_text = self.driver.find_element(By.TAG_NAME, 'body').text
        self.assertIn('Curso Visible Selenium', body_text)
