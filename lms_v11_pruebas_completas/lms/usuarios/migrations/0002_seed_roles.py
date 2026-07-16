from django.db import migrations


ROLES = [
    ('estudiante', 'Estudiante', '', 1),
    ('docente', 'Docente', '', 2),
    ('administrador', 'Administrador', '', 3),
]


def seed_roles(apps, schema_editor):
    Rol = apps.get_model('usuarios', 'Rol')
    for codigo, nombre, descripcion, orden in ROLES:
        Rol.objects.get_or_create(
            codigo=codigo,
            defaults={'nombre': nombre, 'descripcion': descripcion, 'orden': orden}
        )


def unseed_roles(apps, schema_editor):
    Rol = apps.get_model('usuarios', 'Rol')
    Rol.objects.filter(codigo__in=[r[0] for r in ROLES]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('usuarios', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_roles, unseed_roles),
    ]
