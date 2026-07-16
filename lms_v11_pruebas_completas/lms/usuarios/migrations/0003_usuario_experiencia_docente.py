from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('usuarios', '0002_seed_roles'),
    ]

    operations = [
        migrations.AddField(
            model_name='usuario',
            name='anios_experiencia',
            field=models.PositiveSmallIntegerField(
                blank=True, null=True,
                help_text='Solo aplica a docentes: años de experiencia impartiendo clases.',
                verbose_name='Años de experiencia',
            ),
        ),
        migrations.AddField(
            model_name='usuario',
            name='especialidad',
            field=models.CharField(
                blank=True, max_length=150,
                help_text='Solo aplica a docentes: área o especialidad principal (ej: Bases de Datos).',
                verbose_name='Especialidad / área docente',
            ),
        ),
    ]
