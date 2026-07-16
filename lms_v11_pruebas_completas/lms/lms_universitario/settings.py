"""
Django settings for lms_universitario project.
Sistema LMS Universitario - José De Gracia - Desarrollo IX
Versión: MariaDB
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# La clave se toma de la variable de entorno DJANGO_SECRET_KEY en
# despliegues reales; el valor por defecto solo se usa para desarrollo
# local y debe cambiarse (o mejor, definirse por variable de entorno)
# antes de desplegar a producción.
SECRET_KEY = os.environ.get(
    'DJANGO_SECRET_KEY',
    'django-insecure-lms-universitario-jose-de-gracia-2026-cambiar-en-produccion',
)

DEBUG = True

ALLOWED_HOSTS = ['*']

# ── Identidad del proyecto ──
# Nombre original y refrán (slogan) del sistema, usados en toda la interfaz
# a través del context processor 'usuarios.context_processors.marca_institucional'.
PROJECT_NAME = 'NexoAcadémico'
PROJECT_SLOGAN = 'Tu universidad, conectada en un solo lugar.'


INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Apps del proyecto
    'usuarios',
    'cursos',
    'evaluaciones',
    'reportes',
    'notificaciones',
    'academico',
    'facultades',
    'matricula_utp',
    'aula_virtual',
    # Terceros
    'crispy_forms',
    'crispy_bootstrap5',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'lms_universitario.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.media',
                'usuarios.context_processors.marca_institucional',
                'notificaciones.context_processors.notificaciones_globales',
            ],
        },
    },
]

WSGI_APPLICATION = 'lms_universitario.wsgi.application'

# ✅ Base de datos MariaDB
# Asegúrate de tener MariaDB instalado y el usuario/contraseña configurado.
# Ejecuta primero: scripts/crear_bd.sql en MariaDB
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'plataforma_educativa',
        'USER': 'lms_user',
        # También configurable por variable de entorno DJANGO_DB_PASSWORD
        # (el valor por defecto es solo para desarrollo local).
        'PASSWORD': os.environ.get('DJANGO_DB_PASSWORD', 'lms_password_2026'),
        'HOST': '127.0.0.1',
        'PORT': '3307',
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'es-pa'
TIME_ZONE = 'America/Panama'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

AUTH_USER_MODEL = 'usuarios.Usuario'

LOGIN_URL = '/usuarios/login/'
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/'

CRISPY_ALLOWED_TEMPLATE_PACKS = 'bootstrap5'
CRISPY_TEMPLATE_PACK = 'bootstrap5'
