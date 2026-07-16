"""
Configuración de Django exclusiva para EJECUTAR LAS PRUEBAS
(unitarias, de integración, de sistema y de regresión).

No reemplaza a settings.py: hereda de él (incluyendo la conexión
a MariaDB) y solo ajusta ajustes propios de la ejecución de pruebas.
Django crea y destruye automáticamente una base de datos temporal
'test_plataforma_educativa' en MariaDB para correr la suite.
"""
from .settings import *  # noqa

PASSWORD_HASHERS = ['django.contrib.auth.hashers.MD5PasswordHasher']

EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'

DEBUG = False
