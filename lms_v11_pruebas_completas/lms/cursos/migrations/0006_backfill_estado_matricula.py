from django.db import migrations


def backfill_estado(apps, schema_editor):
    Matricula = apps.get_model('cursos', 'Matricula')
    Matricula.objects.filter(activa=True).update(estado_id='confirmada')
    Matricula.objects.filter(activa=False).update(estado_id='retirada')


def revertir(apps, schema_editor):
    Matricula = apps.get_model('cursos', 'Matricula')
    Matricula.objects.all().update(estado_id='carrito')


class Migration(migrations.Migration):

    dependencies = [
        ('cursos', '0005_matricula_estado'),
    ]

    operations = [
        migrations.RunPython(backfill_estado, revertir),
    ]
