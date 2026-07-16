from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('cursos', '0004_seed_estados_matricula'),
    ]

    operations = [
        migrations.AddField(
            model_name='matricula',
            name='estado',
            field=models.ForeignKey(default='carrito', on_delete=django.db.models.deletion.PROTECT, related_name='matriculas', to='cursos.estadomatricula', verbose_name='Estado'),
        ),
    ]
