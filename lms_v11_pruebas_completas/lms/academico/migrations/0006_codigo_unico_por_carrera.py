from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('academico', '0005_seed_datos_reales_utp'),
    ]

    operations = [
        migrations.AlterField(
            model_name='asignatura',
            name='codigo',
            field=models.CharField(max_length=20),
        ),
        migrations.AddConstraint(
            model_name='asignatura',
            constraint=models.UniqueConstraint(
                fields=['carrera', 'codigo'], name='unico_codigo_por_carrera'
            ),
        ),
    ]
