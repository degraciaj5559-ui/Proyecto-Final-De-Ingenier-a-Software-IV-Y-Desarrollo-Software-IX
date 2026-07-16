"""
Crea los datos mínimos que espera locustfile.py: un estudiante, un
administrador y 3 cursos con cupos, todos con contraseña 'ClaveSegura123'.

Ejecutar (con el servidor de pruebas ya migrado):

    python manage.py shell --settings=lms_universitario.settings_test \
        < tests_no_funcionales/rendimiento_locust/preparar_datos_locust.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_universitario.settings_test')
django.setup()

from django.contrib.auth import get_user_model
from cursos.models import Curso, PeriodoAcademico
from datetime import date, timedelta

Usuario = get_user_model()

periodo, _ = PeriodoAcademico.objects.get_or_create(
    nombre='Locust-2026', defaults={
        'fecha_inicio': date.today() - timedelta(days=10),
        'fecha_fin': date.today() + timedelta(days=100),
        'activo': True,
    }
)

if not Usuario.objects.filter(username='locust_estudiante').exists():
    u = Usuario(username='locust_estudiante', rol_id='estudiante',
                first_name='Locust', last_name='Estudiante', email='locust_est@example.com')
    u.set_password('ClaveSegura123')
    u.save()

if not Usuario.objects.filter(username='locust_admin').exists():
    a = Usuario(username='locust_admin', rol_id='administrador',
                first_name='Locust', last_name='Admin', email='locust_admin@example.com')
    a.set_password('ClaveSegura123')
    a.save()

for i in range(1, 4):
    Curso.objects.get_or_create(
        codigo=f'LOCUST-{i}',
        defaults={'nombre': f'Curso de carga {i}', 'creditos': 3, 'periodo': periodo, 'cupo_maximo': 100}
    )

print('Datos de Locust listos: locust_estudiante / locust_admin (contraseña ClaveSegura123), 3 cursos.')
