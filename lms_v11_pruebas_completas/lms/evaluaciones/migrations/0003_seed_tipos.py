from django.db import migrations


TIPOS = [
    ('examen', 'Examen', 1),
    ('tarea', 'Tarea', 2),
    ('proyecto', 'Proyecto', 3),
    ('quiz', 'Quiz', 4),
    ('participacion', 'Participación', 5),
]


def seed_tipos(apps, schema_editor):
    TipoEvaluacion = apps.get_model('evaluaciones', 'TipoEvaluacion')
    for codigo, nombre, orden in TIPOS:
        TipoEvaluacion.objects.get_or_create(codigo=codigo, defaults={'nombre': nombre, 'orden': orden})


def unseed_tipos(apps, schema_editor):
    TipoEvaluacion = apps.get_model('evaluaciones', 'TipoEvaluacion')
    TipoEvaluacion.objects.filter(codigo__in=[t[0] for t in TIPOS]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('evaluaciones', '0002_initial'),
    ]

    operations = [
        migrations.RunPython(seed_tipos, unseed_tipos),
    ]
