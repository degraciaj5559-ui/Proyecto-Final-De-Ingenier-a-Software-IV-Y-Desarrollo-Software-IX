"""
Configuración de Django para EJECUTAR LA PRUEBA DE CARGA (Locust) en un
servidor de desarrollo local. Usa MariaDB, igual que settings.py, pero
contra una base de datos separada ('plataforma_educativa_carga') para
no mezclar los datos generados por Locust con los datos reales.
Locust necesita un servidor real (runserver) corriendo en un proceso
aparte durante todo el tiempo de la prueba.

Antes de usar esta configuración, crea la base de datos de carga:
    CREATE DATABASE IF NOT EXISTS plataforma_educativa_carga
        CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
    GRANT ALL PRIVILEGES ON plataforma_educativa_carga.* TO 'lms_user'@'localhost';
    GRANT ALL PRIVILEGES ON plataforma_educativa_carga.* TO 'lms_user'@'127.0.0.1';
    FLUSH PRIVILEGES;

Uso:
    python manage.py migrate --settings=lms_universitario.settings_carga
    python manage.py shell --settings=lms_universitario.settings_carga \
        < tests_no_funcionales/rendimiento_locust/preparar_datos_locust.py
    python manage.py runserver --settings=lms_universitario.settings_carga
    # en otra terminal:
    locust -f tests_no_funcionales/rendimiento_locust/locustfile.py --host=http://127.0.0.1:8000
"""
from .settings import *  # noqa

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'plataforma_educativa_carga',
        'USER': 'lms_user',
        'PASSWORD': os.environ.get('DJANGO_DB_PASSWORD', 'lms_password_2026'),
        'HOST': '127.0.0.1',
        'PORT': '3306',
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}

DEBUG = False
