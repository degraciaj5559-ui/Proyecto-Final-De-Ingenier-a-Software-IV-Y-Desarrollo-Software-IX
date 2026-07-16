from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('academico', '0008_seed_catalogos_electivas_utp'),
    ]

    operations = [
        migrations.AddField(
            model_name='carrera',
            name='total_creditos_oficial',
            field=models.PositiveSmallIntegerField(
                null=True, blank=True,
                help_text='Total de créditos declarado en el plan de estudio oficial (FUTP-SG-JRHA-04-1)'
            ),
        ),
        migrations.AddField(
            model_name='carrera',
            name='vigente_desde_texto',
            field=models.CharField(
                max_length=150, blank=True,
                help_text='Período a partir del cual rige este plan de estudio (ej. "I Semestre de 2025")'
            ),
        ),
        migrations.AddField(
            model_name='carrera',
            name='duracion_texto',
            field=models.CharField(
                max_length=150, blank=True,
                help_text='Duración oficial de la carrera cuando el plan la indica explícitamente'
            ),
        ),
        migrations.AddField(
            model_name='carrera',
            name='titulo_intermedio_texto',
            field=models.CharField(
                max_length=300, blank=True,
                help_text='Título intermedio que otorga la carrera y en qué momento, si el plan lo contempla'
            ),
        ),
        migrations.AddField(
            model_name='carrera',
            name='aprobacion_y_modificaciones_texto',
            field=models.TextField(
                blank=True,
                help_text='Historial real de aprobación y modificaciones del Consejo Académico, '
                          'tal como aparece impreso en el plan de estudio oficial'
            ),
        ),
        migrations.AddField(
            model_name='carrera',
            name='requisitos_graduacion_texto',
            field=models.TextField(
                blank=True,
                help_text='Requisitos de graduación adicionales del plan (créditos electivos '
                          'mínimos, horas de pasantía, etc.), cuando el plan los declara aparte'
            ),
        ),
    ]
