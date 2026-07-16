from django.db import migrations


TIPOS_RECURSO_NUEVOS = [
    ('pagina', 'Página', 'fa-file-lines', 5),
    ('paquete_interactivo', 'Paquete interactivo (SCORM/H5P)', 'fa-cubes', 6),
]

PLATAFORMAS_VIDEO = [
    ('zoom', 'Zoom', 'fa-video', 1),
    ('meet', 'Google Meet', 'fa-video', 2),
    ('teams', 'Microsoft Teams', 'fa-video', 3),
    ('otro', 'Otra plataforma', 'fa-link', 4),
]


def seed(apps, schema_editor):
    TipoRecurso = apps.get_model('aula_virtual', 'TipoRecurso')
    PlataformaVideo = apps.get_model('aula_virtual', 'PlataformaVideo')

    for codigo, nombre, icono, orden in TIPOS_RECURSO_NUEVOS:
        TipoRecurso.objects.get_or_create(codigo=codigo, defaults={'nombre': nombre, 'icono_fa': icono, 'orden': orden})

    for codigo, nombre, icono, orden in PLATAFORMAS_VIDEO:
        PlataformaVideo.objects.get_or_create(codigo=codigo, defaults={'nombre': nombre, 'icono_fa': icono, 'orden': orden})


def unseed(apps, schema_editor):
    TipoRecurso = apps.get_model('aula_virtual', 'TipoRecurso')
    PlataformaVideo = apps.get_model('aula_virtual', 'PlataformaVideo')
    TipoRecurso.objects.filter(codigo__in=[x[0] for x in TIPOS_RECURSO_NUEVOS]).delete()
    PlataformaVideo.objects.filter(codigo__in=[x[0] for x in PLATAFORMAS_VIDEO]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('aula_virtual', '0003_asignacionrevision_grupocurso_plataformavideo_and_more'),
    ]

    operations = [
        migrations.RunPython(seed, unseed),
    ]
