from django.db import migrations


ESTADOS = [
    ('carrito', 'En carrito', 1),
    ('confirmada', 'Confirmada', 2),
    ('retirada', 'Retirada', 3),
]


def seed_estados(apps, schema_editor):
    EstadoMatricula = apps.get_model('cursos', 'EstadoMatricula')
    for codigo, nombre, orden in ESTADOS:
        EstadoMatricula.objects.get_or_create(codigo=codigo, defaults={'nombre': nombre, 'orden': orden})


def unseed_estados(apps, schema_editor):
    EstadoMatricula = apps.get_model('cursos', 'EstadoMatricula')
    EstadoMatricula.objects.filter(codigo__in=[e[0] for e in ESTADOS]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('cursos', '0003_estadomatricula_matricula_fecha_confirmacion_and_more'),
    ]

    operations = [
        migrations.RunPython(seed_estados, unseed_estados),
    ]
