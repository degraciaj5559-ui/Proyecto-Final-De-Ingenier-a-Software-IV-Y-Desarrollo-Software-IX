from django.db import migrations


TIPOS = [
    ('info', 'Información', 1),
    ('success', 'Éxito', 2),
    ('warning', 'Advertencia', 3),
    ('danger', 'Error', 4),
]


def seed_tipos(apps, schema_editor):
    TipoNotificacion = apps.get_model('notificaciones', 'TipoNotificacion')
    for codigo, nombre, orden in TIPOS:
        TipoNotificacion.objects.get_or_create(codigo=codigo, defaults={'nombre': nombre, 'orden': orden})


def unseed_tipos(apps, schema_editor):
    TipoNotificacion = apps.get_model('notificaciones', 'TipoNotificacion')
    TipoNotificacion.objects.filter(codigo__in=[t[0] for t in TIPOS]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('notificaciones', '0002_initial'),
    ]

    operations = [
        migrations.RunPython(seed_tipos, unseed_tipos),
    ]
