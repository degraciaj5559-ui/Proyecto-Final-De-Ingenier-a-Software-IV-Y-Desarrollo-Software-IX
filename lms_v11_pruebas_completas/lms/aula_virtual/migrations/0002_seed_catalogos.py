from django.db import migrations


TIPOS_RECURSO = [
    ('archivo', 'Archivo', 'fa-file-arrow-down', 1),
    ('enlace', 'Enlace', 'fa-link', 2),
    ('video', 'Video', 'fa-circle-play', 3),
    ('documento', 'Documento', 'fa-file-lines', 4),
]

ESTADOS_ENTREGA = [
    ('pendiente', 'Pendiente', 1),
    ('entregada', 'Entregada', 2),
    ('tarde', 'Entregada tarde', 3),
    ('calificada', 'Calificada', 4),
]

TIPOS_PREGUNTA = [
    ('opcion_multiple', 'Opción múltiple', 1),
    ('verdadero_falso', 'Verdadero / Falso', 2),
]

TIPOS_EVENTO = [
    ('clase', 'Clase', '#3b82f6', 1),
    ('tarea', 'Entrega de tarea', '#f59e0b', 2),
    ('examen', 'Examen / Cuestionario', '#8b5cf6', 3),
    ('institucional', 'Institucional', '#0f766e', 4),
    ('personal', 'Personal', '#64748b', 5),
]

ESTADOS_ASISTENCIA = [
    ('presente', 'Presente', '#22c55e', 1),
    ('ausente', 'Ausente', '#ef4444', 2),
    ('tardanza', 'Tardanza', '#f59e0b', 3),
    ('justificado', 'Justificado', '#3b82f6', 4),
]


def seed_catalogos(apps, schema_editor):
    TipoRecurso = apps.get_model('aula_virtual', 'TipoRecurso')
    EstadoEntrega = apps.get_model('aula_virtual', 'EstadoEntrega')
    TipoPregunta = apps.get_model('aula_virtual', 'TipoPregunta')
    TipoEvento = apps.get_model('aula_virtual', 'TipoEvento')
    EstadoAsistencia = apps.get_model('aula_virtual', 'EstadoAsistencia')

    for codigo, nombre, icono, orden in TIPOS_RECURSO:
        TipoRecurso.objects.get_or_create(codigo=codigo, defaults={'nombre': nombre, 'icono_fa': icono, 'orden': orden})

    for codigo, nombre, orden in ESTADOS_ENTREGA:
        EstadoEntrega.objects.get_or_create(codigo=codigo, defaults={'nombre': nombre, 'orden': orden})

    for codigo, nombre, orden in TIPOS_PREGUNTA:
        TipoPregunta.objects.get_or_create(codigo=codigo, defaults={'nombre': nombre, 'orden': orden})

    for codigo, nombre, color, orden in TIPOS_EVENTO:
        TipoEvento.objects.get_or_create(codigo=codigo, defaults={'nombre': nombre, 'color': color, 'orden': orden})

    for codigo, nombre, color, orden in ESTADOS_ASISTENCIA:
        EstadoAsistencia.objects.get_or_create(codigo=codigo, defaults={'nombre': nombre, 'color': color, 'orden': orden})


def unseed_catalogos(apps, schema_editor):
    TipoRecurso = apps.get_model('aula_virtual', 'TipoRecurso')
    EstadoEntrega = apps.get_model('aula_virtual', 'EstadoEntrega')
    TipoPregunta = apps.get_model('aula_virtual', 'TipoPregunta')
    TipoEvento = apps.get_model('aula_virtual', 'TipoEvento')
    EstadoAsistencia = apps.get_model('aula_virtual', 'EstadoAsistencia')

    TipoRecurso.objects.filter(codigo__in=[x[0] for x in TIPOS_RECURSO]).delete()
    EstadoEntrega.objects.filter(codigo__in=[x[0] for x in ESTADOS_ENTREGA]).delete()
    TipoPregunta.objects.filter(codigo__in=[x[0] for x in TIPOS_PREGUNTA]).delete()
    TipoEvento.objects.filter(codigo__in=[x[0] for x in TIPOS_EVENTO]).delete()
    EstadoAsistencia.objects.filter(codigo__in=[x[0] for x in ESTADOS_ASISTENCIA]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('aula_virtual', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_catalogos, unseed_catalogos),
    ]
