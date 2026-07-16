# Completa el último tramo de fidelidad al PDF: el texto administrativo
# que aparece al pie de cada plan de estudio (reuniones y fechas de
# aprobación/modificación del Consejo Académico, período de vigencia,
# título intermedio cuando aplica, y requisitos de graduación
# adicionales que el plan declara aparte de la malla curricular).

from django.db import migrations

# cod_carrera -> dict con los campos administrativos
METADATA = {
    'LIQ': dict(
        total_creditos_oficial=209,
        vigente_desde_texto='I Semestre de 2025',
        duracion_texto='',
        titulo_intermedio_texto='',
        aprobacion_y_modificaciones_texto=(
            'Aprobado por el Consejo Académico en reunión extraordinaria 12/2024 '
            'del 10 de diciembre de 2024.'
        ),
        requisitos_graduacion_texto='',
    ),
    'LCEB': dict(
        total_creditos_oficial=156,
        vigente_desde_texto='I Semestre de 2024',
        duracion_texto='',
        titulo_intermedio_texto=(
            'Técnico en Comunicación Ejecutiva Bilingüe, al culminar el II año completo.'
        ),
        aprobacion_y_modificaciones_texto=(
            'Aprobado por el Consejo Académico en reunión Nº 6/2004 del 9 de julio de 2004, '
            'con modificaciones en reunión ordinaria Nº 03-2006 del 7 de abril de 2006; '
            'sesión ordinaria Nº 03-2008 del 11 de julio de 2008; reunión Nº 03-2010 '
            '(extraordinaria) del 26 de mayo de 2010; sesión ordinaria Nº 10-2015 del 16 de '
            'octubre de 2015; CACAD-R-01-2021 y 02-2021 del 5 de enero de 2021; '
            'CACAD-R-04-2023 del 8 de septiembre de 2023; y CACAD-R-OD-02-2024 del 1 de '
            'marzo de 2024.'
        ),
        requisitos_graduacion_texto='',
    ),
    'LIC': dict(
        total_creditos_oficial=223,
        vigente_desde_texto='I Semestre de 2025',
        duracion_texto='',
        titulo_intermedio_texto='',
        aprobacion_y_modificaciones_texto=(
            'Aprobado por el Consejo Académico en reunión Nº 11/1999 del 9 de marzo de 1999, '
            'con modificaciones en reunión Nº 10-2002 del 13 de diciembre de 2002; reunión '
            'extraordinaria Nº 10-2003 del 14 de noviembre de 2003; reunión Nº 01-2006 del 10 '
            'de febrero de 2006; modificación Nº 01-2008 del 7 de marzo de 2008; sesión '
            'ordinaria Nº 03-2008 del 11 de julio de 2008; reunión Nº 03-2010 (extraordinaria) '
            'del 26 de mayo de 2010; sesión ordinaria Nº 10-2015 del 16 de octubre de 2015; '
            'reunión ordinaria Nº 11-2015 del 16 de noviembre de 2015; CACAD-Reunión-01-2021 '
            'y 02-2021 del 5 de enero de 2021; CACAD-Reunión-04-2023 del 8 de septiembre de '
            '2023; CACAD-Reunión-02-2024 del 1 de marzo de 2024; y CACAD-Reunión 11-2024 del '
            '21 de noviembre de 2024.'
        ),
        requisitos_graduacion_texto='',
    ),
    'LIMP': dict(
        total_creditos_oficial=213,
        vigente_desde_texto='I Semestre de 2025',
        duracion_texto='',
        titulo_intermedio_texto='',
        aprobacion_y_modificaciones_texto=(
            'Aprobado por el Consejo Académico en reunión extraordinaria 1/2006 del 10 de '
            'febrero de 2006, con modificación en sesión ordinaria Nº 03-2008 del 11 de julio '
            'de 2008; reunión Nº 03-2010 (extraordinaria) del 26 de mayo de 2010; reunión Nº '
            '05-2011 del 21 de octubre de 2011; sesión ordinaria Nº 10-2015 del 16 de octubre '
            'de 2015; reunión Nº 11-2015 del 16 de noviembre de 2015; CACAD-Reunión-01-2021 y '
            '02-2021 del 5 de enero de 2021; CACAD-Reunión-04-2023 del 8 de septiembre de '
            '2023; CACAD-Reunión-02-2024 del 1 de marzo de 2024; y CACAD-Reunión 11-2024 del '
            '21 de noviembre de 2024.'
        ),
        requisitos_graduacion_texto='Optativas (OP): hasta 10 créditos.',
    ),
    'LIE': dict(
        total_creditos_oficial=182,
        vigente_desde_texto='I Semestre de 2024',
        duracion_texto='',
        titulo_intermedio_texto='',
        aprobacion_y_modificaciones_texto=(
            'Aprobado por el Consejo Académico en reunión Nº 22/1993 del 13 de diciembre de '
            '1993, con modificaciones en la sesión ordinaria Nº 03 del 3 de abril de 2003; '
            'reunión ordinaria Nº 11-2015 del 16 de noviembre de 2015; sesión ordinaria Nº '
            '08-2017 del 1º de septiembre de 2017; reunión ordinaria Nº 08-2019 del 9 de '
            'agosto de 2019; CACAD-R-01-2021 y 02-2021 del 5 de enero de 2021; CACAD-R-04-2023 '
            'del 8 de septiembre de 2023; y CACAD-R-OD-02-2024 del 1 de marzo de 2024.'
        ),
        requisitos_graduacion_texto=(
            'Tomar 15 créditos de materias optativas complementarias. Tomar 16 créditos de '
            'materias electivas de la especialidad. Realizar 160 horas de pasantías '
            'profesionales.'
        ),
    ),
    'LIEM': dict(
        total_creditos_oficial=243,
        vigente_desde_texto='I Semestre de 2025',
        duracion_texto='',
        titulo_intermedio_texto='',
        aprobacion_y_modificaciones_texto=(
            'Aprobado por el Consejo Académico en reunión Nº 22/1993 del 13 de diciembre de '
            '1993, con modificaciones en reunión Nº 1-2002 del 13 de diciembre de 2002; '
            'reunión Nº 02-2004 del 5 de marzo de 2004; Consejo Académico Nº 05-2006 del 7 de '
            'julio de 2006; sesión ordinaria Nº 03-2008 del 11 de julio de 2008; reunión '
            '02-2010 del 5 de marzo de 2010; reunión Nº 03-2010 del 26 de mayo de 2010; sesión '
            'ordinaria Nº 10-2015 del 16 de octubre de 2015; Consejo Académico Nº 01-2016 del '
            '19 de febrero de 2016; reunión 08-2017 del 1º de septiembre de 2017; reunión Nº '
            '08-2019 del 9 de agosto de 2019; CACAD-Reunión-01-2021 y 02-2021 del 5 de enero '
            'de 2021; CACAD-Reunión-04-2023 del 8 de septiembre de 2023; '
            'CACAD-Reunión-02-2024 del 1 de marzo de 2024; y CACAD-Reunión-12-2024 del 10 de '
            'diciembre de 2024.'
        ),
        requisitos_graduacion_texto=(
            'Tomar y aprobar 12 créditos de materias electivas complementarias. Tomar y '
            'aprobar 8 créditos de materias electivas de especialidad. Realizar 160 horas de '
            'pasantías profesionales. Si el estudiante realiza y aprueba la práctica '
            'profesional como Trabajo de Graduación I y II, se le reconocerá como aprobado el '
            'requisito de realización de pasantía profesional.'
        ),
    ),
    'LILCS': dict(
        total_creditos_oficial=220,
        vigente_desde_texto='I Semestre de 2025',
        duracion_texto='',
        titulo_intermedio_texto='',
        aprobacion_y_modificaciones_texto=(
            'Aprobado por el Consejo Académico en reunión Nº 11/2015 del 16 de noviembre de '
            '2015, modificado en CACAD-Reunión-01-2021 y 02-2021 del 5 de enero de 2021; '
            'CACAD-Reunión-04-2023 del 8 de septiembre de 2023; CACAD-Reunión-02-2024 del 1 de '
            'marzo de 2024; y CACAD-Reunión 11-2024 del 21 de noviembre de 2024.'
        ),
        requisitos_graduacion_texto='',
    ),
    'LIMI': dict(
        total_creditos_oficial=247,
        vigente_desde_texto='I Semestre de 2025',
        duracion_texto='',
        titulo_intermedio_texto='',
        aprobacion_y_modificaciones_texto=(
            'Aprobado por el Consejo Académico en reunión extraordinaria 10/2003 del 14 de '
            'noviembre de 2003, con modificación en reunión Nº 01-2006 del 10 de febrero de '
            '2006; sesión ordinaria Nº 03-2008 del 11 de julio de 2008; reunión Nº 03-2010 '
            '(extraordinaria) del 6 de mayo de 2010; reunión extraordinaria Nº 04-2010 del 2 '
            'de agosto de 2010; sesión Nº 04-2014 del 8 de agosto de 2014; sesión ordinaria '
            'Nº 10-2015 del 16 de octubre de 2015; CACAD-R-01-2021 y 02-2021 del 5 de enero de '
            '2021; CACAD-R-04-2023 del 8 de septiembre de 2023; CACAD-R-OD-02-2024 del 1 de '
            'marzo de 2024; y CACAD-Reunión 07-2024 del 2 de agosto de 2024.'
        ),
        requisitos_graduacion_texto='',
    ),
    'LIA': dict(
        total_creditos_oficial=236,
        vigente_desde_texto='I Semestre de 2025',
        duracion_texto='',
        titulo_intermedio_texto='',
        aprobacion_y_modificaciones_texto=(
            'Aprobado por el Consejo Académico en reunión Nº 2/2010 del 5 de marzo de 2010, '
            'con modificación en reunión Nº 03-2010 (extraordinaria) del 26 de mayo de 2010; '
            'sesión ordinaria Nº 10-2015 del 16 de octubre de 2015; CACAD-Reunión-01-2021 y '
            '02-2021 del 5 de enero de 2021; CACAD-Reunión-04-2023 del 8 de septiembre de '
            '2023; CACAD-Reunión-02-2024 del 1 de marzo de 2024; y reunión-12-2024 (fecha '
            'impresa en el PDF como "10 de noviembre de 2025").'
        ),
        requisitos_graduacion_texto='',
    ),
    'LCS': dict(
        total_creditos_oficial=153,
        vigente_desde_texto='I Semestre de 2024',
        duracion_texto='4 años y 3 veranos',
        titulo_intermedio_texto=(
            'Título Técnico al completar 131 de los 153 créditos totales (equivalente a '
            'aprobar hasta el II semestre del III año); la Licenciatura se completa con los '
            '153 créditos totales.'
        ),
        aprobacion_y_modificaciones_texto=(
            'Aprobado en reunión ordinaria virtual Nº 8/2020 del 9 de octubre de 2020, '
            'modificado en CACAD-R-01-2021 y 02-2021 del 5 de enero de 2021; CACAD-R-04-2023 '
            'del 8 de septiembre de 2023; y CACAD-R-OD-02-2024 del 1 de marzo de 2024.'
        ),
        requisitos_graduacion_texto='',
    ),
    'LDGS': dict(
        total_creditos_oficial=166,
        vigente_desde_texto='I Semestre de 2024',
        duracion_texto='',
        titulo_intermedio_texto=(
            'Técnico en Ingeniería con especialización en Desarrollo y Gestión de Software, '
            'al culminar el tercer año.'
        ),
        aprobacion_y_modificaciones_texto=(
            'Aprobado por el Consejo Académico en reunión ordinaria Nº 3/2022 del 11 de marzo '
            'de 2022, modificado en CACAD-R-04-2023 del 8 de septiembre de 2023; y '
            'CACAD-R-OD-02-2024 del 1 de marzo de 2024.'
        ),
        requisitos_graduacion_texto='',
    ),
}


def seed_metadata(apps, schema_editor):
    Carrera = apps.get_model('academico', 'Carrera')
    for cod_carrera, datos in METADATA.items():
        try:
            carrera = Carrera.objects.get(codigo=cod_carrera)
        except Carrera.DoesNotExist:
            continue
        for campo, valor in datos.items():
            setattr(carrera, campo, valor)
        carrera.save()


def unseed_metadata(apps, schema_editor):
    Carrera = apps.get_model('academico', 'Carrera')
    for cod_carrera in METADATA:
        try:
            carrera = Carrera.objects.get(codigo=cod_carrera)
        except Carrera.DoesNotExist:
            continue
        carrera.total_creditos_oficial = None
        carrera.vigente_desde_texto = ''
        carrera.duracion_texto = ''
        carrera.titulo_intermedio_texto = ''
        carrera.aprobacion_y_modificaciones_texto = ''
        carrera.requisitos_graduacion_texto = ''
        carrera.save()


class Migration(migrations.Migration):

    dependencies = [
        ('academico', '0009_metadata_administrativa_planes'),
    ]

    operations = [
        migrations.RunPython(seed_metadata, unseed_metadata),
    ]
