# Cierra la última brecha estructural señalada al usuario: los catálogos
# de electivas se guardaban como una sola lista plana por carrera, sin
# indicar a cuál casilla genérica del plan de estudio (columna
# "REQUISITOS") corresponde cada opción. Esto era inofensivo para la
# mayoría de las carreras (una sola casilla, un solo catálogo: "0676",
# "1835", "0490", "1779"), pero en Ing. Eléctrica y en Ing. Electromecánica
# el PDF define VARIAS casillas distintas, cada una con su propio
# catálogo de opciones, que NO deben mezclarse:
#
#   Ing. Eléctrica (LIE):
#     - 0848 "Electivas de Esp. Área de Potencia"  -> 9 cursos
#     - 0863 "Optativa Complementaria"             -> 19 cursos
#     - 1178 "Asignaturas Electivas" (telecom + control + electrónica) -> 42 cursos
#
#   Ing. Electromecánica (LIEM):
#     - 1178 "Asignaturas Electivas" -> 31 cursos
#     - 1752 "Electiva Complementaria" -> 16 cursos
#
# Esta migración:
#   1) agrega el campo Asignatura.casilla_generica_codigo
#   2) lo llena para las CASILLAS mismas (las filas que ya existían en la
#      malla obligatoria con es_electiva=True, ej. '0676a', '0863b',
#      '1178c'), usando su propio código base sin el sufijo de letra
#   3) lo llena para las OPCIONES de catálogo (es_electiva=True,
#      periodo_tipo='anual'), separando LIE y LIEM en sus casillas reales
#      y usando la casilla única correspondiente para el resto de
#      carreras.

import re
from django.db import migrations, models

SUFFIX_RE = re.compile(r'^(\d{3,4})([a-h])$')


def base_codigo(codigo):
    m = SUFFIX_RE.match(codigo)
    return m.group(1) if m else codigo


# --- Ing. Eléctrica: split del catálogo plano en sus 3 casillas reales ---
LIE_TELECOM = ['1148', '1149', '1150', '1151', '0882', '0881', '0883', '0884',
               '1152', '1155', '1156', '1157', '1158', '1159', '1160', '1161']
LIE_CONTROL = ['1163', '0887', '0888', '0889', '0891', '1164', '1167', '1170',
               '1171', '1172', '1174']
LIE_ELECTRONICA = ['0894', '0893', '0895', '0896', '1137', '2403', '1139', '1140',
                    '1141', '1142', '1143', '1144', '1145', '1146', '1147']
LIE_1178 = LIE_TELECOM + LIE_CONTROL + LIE_ELECTRONICA  # 42 cursos
LIE_0848 = ['1122', '1124', '1125', '1127', '1128', '1130', '1132', '1133', '1134']  # 9
LIE_0863 = ['3021', '6306', '8035', '3063', '7982', '0764', '3020', '6326', '6322',
            '8424', '4389', '3055', '7686', '3053', '0710', '7690', '8617', '8616',
            '8819']  # 19

# --- Ing. Electromecánica: split del catálogo plano en sus 2 casillas reales ---
LIEM_1178 = ['7902', '7907', '8883', '8880', '8884', '8885', '8886', '7953', '8887',
             '8888', '1124', '1125', '1130', '1131', '1132', '1133', '1134', '1163',
             '1164', '1166', '1167', '1168', '1169', '1171', '1172', '1174', '1136',
             '1137', '1138', '1143', '1147']  # 31
LIEM_1752 = ['3055', '7686', '3053', '0710', '7690', '8617', '8616', '8819', '8030',
             '8035', '3063', '7982', '0764', '3020', '8424', '4389']  # 16

# Resto de carreras: catálogo único -> una sola casilla
CASILLA_UNICA_POR_CARRERA = {
    'LIQ': '1835',
    'LIC': '0676',
    'LIMP': '0676',
    'LIMI': '0490',
    'LIA': '1779',
    'LILCS': '0676',
}


def construir_mapa_lie():
    mapa = {}
    for c in LIE_1178:
        mapa[c] = '1178'
    for c in LIE_0848:
        mapa[c] = '0848'
    for c in LIE_0863:
        mapa[c] = '0863'
    return mapa


def construir_mapa_liem():
    mapa = {}
    for c in LIEM_1178:
        mapa[c] = '1178'
    for c in LIEM_1752:
        mapa[c] = '1752'
    return mapa


def etiquetar_casillas(apps, schema_editor):
    Asignatura = apps.get_model('academico', 'Asignatura')

    mapa_lie = construir_mapa_lie()
    mapa_liem = construir_mapa_liem()

    for asignatura in Asignatura.objects.filter(es_electiva=True):
        carrera_codigo = asignatura.carrera.codigo

        if asignatura.periodo_tipo != 'anual':
            # Es la casilla misma dentro de la malla obligatoria
            # (p.ej. '0676a', '0863b', '1178c'): la casilla es su propio
            # código base.
            asignatura.casilla_generica_codigo = base_codigo(asignatura.codigo)
        else:
            # Es una opción del catálogo.
            if carrera_codigo == 'LIE':
                casilla = mapa_lie.get(asignatura.codigo)
            elif carrera_codigo == 'LIEM':
                casilla = mapa_liem.get(asignatura.codigo)
            else:
                casilla = CASILLA_UNICA_POR_CARRERA.get(carrera_codigo)

            if casilla:
                asignatura.casilla_generica_codigo = casilla

        asignatura.save(update_fields=['casilla_generica_codigo'])


def revertir(apps, schema_editor):
    Asignatura = apps.get_model('academico', 'Asignatura')
    Asignatura.objects.filter(es_electiva=True).update(casilla_generica_codigo='')


class Migration(migrations.Migration):

    dependencies = [
        ('academico', '0011_agregar_curso_18_electromecanica'),
    ]

    operations = [
        migrations.AddField(
            model_name='asignatura',
            name='casilla_generica_codigo',
            field=models.CharField(
                max_length=20, blank=True,
                help_text='Solo para opciones de catálogo (es_electiva=True): código de la '
                          'casilla genérica del plan de estudio que esta opción llena (p.ej. '
                          '"0676", "0848", "0863", "1178", "1752"). Necesario porque una misma '
                          'carrera puede tener varias casillas electivas distintas, cada una '
                          'con su propio catálogo de opciones (p.ej. Ing. Eléctrica separa '
                          '"0848 Electivas de Esp. Área de Potencia" de "0863 Optativa '
                          'Complementaria" y de "1178 Asignaturas Electivas", cada una con '
                          'cursos distintos que no deben mezclarse).',
            ),
        ),
        migrations.RunPython(etiquetar_casillas, revertir),
    ]
