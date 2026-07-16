# Completa el único hueco que quedaba pendiente: el ítem Nº 18 del plan
# de Ing. Electromecánica, cuya fila se había perdido en la extracción
# del PDF a texto. El usuario confirmó el dato real revisando el PDF
# original:
#
#   NUM. ASIG. 18 | COD. ASIG. 8420 | METODOLOGÍA DE LA INVESTIGACIÓN
#   CLAS. 3 | LAB. 0 | CRED. 3 | REQUISITOS (COD-ASIG.) 8360
#
# Ubicación en la malla: II AÑO PRIMER SEMESTRE (entre el ítem 17
# "Historia de Panamá" y el ítem 19 "Matemática Superiores para Ing.").
# El prerrequisito 8360 (Comunicación Oral y Escrita) corresponde, dentro
# de la malla de Electromecánica ya sembrada en la migración 0007, al
# código real '8360' (antes guardado como '8360d' por el problema de
# sufijos falsos ya corregido; ver migración 0012).
#
# Con esto, el total de créditos de Ing. Electromecánica pasa de 240 a
# 243, cerrando exactamente con el total declarado en el plan oficial.
#
# Esta es la única asignatura de todo el set de datos que NO proviene de
# una extracción directa del texto del PDF (esa fila se perdió en la
# conversión a texto): el código y los demás campos fueron confirmados
# por el usuario contra el PDF original y se dejan tal cual, sin tocar.

from django.db import migrations

SEM1 = 'primer_semestre'

CODIGO = '8420'
NOMBRE = 'Metodología de la Investigación'
ANIO = 2
CREDITOS = 3
HORAS_CLASE = 3
HORAS_LAB = 0
PREREQ_CODIGO = '8360'  # Comunicación Oral y Escrita, dentro de la malla de LIEM


def agregar_asignatura_faltante(apps, schema_editor):
    Carrera = apps.get_model('academico', 'Carrera')
    Anio = apps.get_model('academico', 'Anio')
    Asignatura = apps.get_model('academico', 'Asignatura')

    carrera = Carrera.objects.get(codigo='LIEM')
    anio = Anio.objects.get(numero=ANIO)

    asignatura, _ = Asignatura.objects.get_or_create(
        carrera=carrera,
        codigo=CODIGO,
        defaults={
            'nombre': NOMBRE,
            'anio': anio,
            'creditos': CREDITOS,
            'horas_clase': HORAS_CLASE,
            'horas_laboratorio': HORAS_LAB,
            'requiere_pago_laboratorio': False,
            'es_fundamental': False,
            'es_electiva': False,
            'periodo_tipo': SEM1,
            'requisito_avance_texto': '',
        }
    )

    try:
        prereq = Asignatura.objects.get(carrera=carrera, codigo=PREREQ_CODIGO)
        asignatura.prerequisitos.add(prereq)
    except Asignatura.DoesNotExist:
        pass


def quitar_asignatura_faltante(apps, schema_editor):
    Asignatura = apps.get_model('academico', 'Asignatura')
    Carrera = apps.get_model('academico', 'Carrera')
    carrera = Carrera.objects.get(codigo='LIEM')
    Asignatura.objects.filter(carrera=carrera, codigo=CODIGO).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('academico', '0010_seed_metadata_administrativa'),
    ]

    operations = [
        migrations.RunPython(agregar_asignatura_faltante, quitar_asignatura_faltante),
    ]
