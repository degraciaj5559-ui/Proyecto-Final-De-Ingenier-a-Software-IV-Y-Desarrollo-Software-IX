from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('academico', '0003_seed_catalogos'),
    ]

    operations = [
        migrations.AddField(
            model_name='asignatura',
            name='horas_clase',
            field=models.PositiveSmallIntegerField(
                default=0,
                help_text='Horas de clase semanales (columna "CLAS." del plan de estudio)'
            ),
        ),
        migrations.AddField(
            model_name='asignatura',
            name='horas_laboratorio',
            field=models.PositiveSmallIntegerField(
                default=0,
                help_text='Horas de laboratorio semanales (columna "LAB." del plan de estudio)'
            ),
        ),
        migrations.AddField(
            model_name='asignatura',
            name='requiere_pago_laboratorio',
            field=models.BooleanField(
                default=False,
                help_text='Marca "$$" en el plan de estudio: laboratorio con costo adicional'
            ),
        ),
        migrations.AddField(
            model_name='asignatura',
            name='es_fundamental',
            field=models.BooleanField(
                default=False,
                help_text='Marca "**" en el plan de estudio: materia fundamental de la carrera'
            ),
        ),
        migrations.AddField(
            model_name='asignatura',
            name='es_electiva',
            field=models.BooleanField(
                default=False,
                help_text='Marca "EE" en el plan de estudio: materia electiva'
            ),
        ),
        migrations.AddField(
            model_name='asignatura',
            name='requisito_avance_texto',
            field=models.CharField(
                max_length=200, blank=True,
                help_text='Requisito de avance real del plan (ej. "Cursar segundo año"), '
                          'cuando no es una asignatura específica sino un avance de año.'
            ),
        ),
        migrations.AddField(
            model_name='asignatura',
            name='periodo_tipo',
            field=models.CharField(
                max_length=20,
                choices=[
                    ('primer_semestre', 'Primer Semestre'),
                    ('segundo_semestre', 'Segundo Semestre'),
                    ('verano', 'Verano'),
                    ('anual', 'Anual (sin semestre definido)'),
                ],
                default='anual',
                help_text='En qué parte del año del plan de estudio se cursa (I/II Semestre o Verano)'
            ),
        ),
    ]
