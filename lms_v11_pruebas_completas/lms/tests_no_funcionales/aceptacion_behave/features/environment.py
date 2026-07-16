"""
environment.py — arranque de Django para las pruebas de aceptación (BDD)
con Behave.

Cada escenario corre dentro de una transacción de base de datos que se
revierte al final (igual que hace django.test.TestCase), así los
escenarios quedan aislados entre sí y no acumulan datos.
"""
import os
import django
from django.test.runner import DiscoverRunner
from django.test.utils import CaptureQueriesContext
from django.db import connection, transaction
from django.test import Client

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_universitario.settings_test')
django.setup()

_runner = DiscoverRunner()


def before_all(context):
    context.django_runner = _runner
    context.old_config = _runner.setup_databases()


def before_scenario(context, scenario):
    context.atomics = []
    # Transacción anidada por conexión, se revierte en after_scenario.
    atomic = transaction.atomic()
    atomic.__enter__()
    context.atomics.append(atomic)
    context.client = Client()


def after_scenario(context, scenario):
    for atomic in reversed(context.atomics):
        transaction.set_rollback(True)
        atomic.__exit__(None, None, None)


def after_all(context):
    _runner.teardown_databases(context.old_config)
