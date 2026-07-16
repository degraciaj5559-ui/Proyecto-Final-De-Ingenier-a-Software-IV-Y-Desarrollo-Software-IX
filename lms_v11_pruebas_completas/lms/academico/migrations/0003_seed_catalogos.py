from django.db import migrations


TURNOS = [
    ('matutino', 'Matutino', 1),
    ('vespertino', 'Vespertino', 2),
    ('nocturno', 'Nocturno', 3),
]

DIAS = [
    ('lunes', 'Lunes', 1),
    ('martes', 'Martes', 2),
    ('miercoles', 'Miércoles', 3),
    ('jueves', 'Jueves', 4),
    ('viernes', 'Viernes', 5),
    ('sabado', 'Sábado', 6),
]


def seed_catalogos(apps, schema_editor):
    Turno = apps.get_model('academico', 'Turno')
    DiaSemana = apps.get_model('academico', 'DiaSemana')

    for codigo, nombre, orden in TURNOS:
        Turno.objects.get_or_create(codigo=codigo, defaults={'nombre': nombre, 'orden': orden})

    for codigo, nombre, orden in DIAS:
        DiaSemana.objects.get_or_create(codigo=codigo, defaults={'nombre': nombre, 'orden': orden})


def unseed_catalogos(apps, schema_editor):
    Turno = apps.get_model('academico', 'Turno')
    DiaSemana = apps.get_model('academico', 'DiaSemana')
    Turno.objects.filter(codigo__in=[t[0] for t in TURNOS]).delete()
    DiaSemana.objects.filter(codigo__in=[d[0] for d in DIAS]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('academico', '0002_initial'),
    ]

    operations = [
        migrations.RunPython(seed_catalogos, unseed_catalogos),
    ]
