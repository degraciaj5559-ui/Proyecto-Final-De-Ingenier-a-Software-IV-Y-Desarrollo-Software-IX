# Sembrado de datos reales tomados de los Planes de Estudio oficiales de la
# Universidad Tecnológica de Panamá (Secretaría General, FUTP-SG-JRHA-04-1).
#
# Se siembran:
#   1. Las 6 facultades reales.
#   2. Las 11 carreras reales, cada una ligada a su facultad.
#   3. Los 5 años del catálogo Anio (1..5), si no existen aún.
#   4. La malla curricular COMPLETA y real de una carrera "bandera":
#      Licenciatura en Desarrollo y Gestión de Software (Fac. Ingeniería de
#      Sistemas Computacionales), con todas sus asignaturas, créditos,
#      horas de clase/laboratorio, prerrequisitos reales (por código) y
#      requisitos de avance ("Haber aprobado tercer año", etc.)
#
# Las demás carreras se dejan sembradas solo con su nombre/facultad (sin
# asignaturas) para no arriesgar errores de transcripción en cientos de
# materias a mano; se puede repetir exactamente este mismo patrón para
# cada una usando el PDF de planes de estudio como fuente.

from django.db import migrations


FACULTADES = [
    ('FCT', 'Ciencias y Tecnología'),
    ('FIC', 'Ingeniería Civil'),
    ('FIE', 'Ingeniería Eléctrica'),
    ('FII', 'Ingeniería Industrial'),
    ('FIM', 'Ingeniería Mecánica'),
    ('FISC', 'Ingeniería de Sistemas Computacionales'),
]

# (codigo_carrera, nombre_carrera, codigo_facultad)
CARRERAS = [
    ('LIQ', 'Licenciatura en Ingeniería Química', 'FCT'),
    ('LCEB', 'Licenciatura en Comunicación Ejecutiva Bilingüe', 'FCT'),
    ('LIC', 'Licenciatura en Ingeniería Civil', 'FIC'),
    ('LIMP', 'Licenciatura en Ingeniería Marítima Portuaria', 'FIC'),
    ('LIE', 'Licenciatura en Ingeniería Eléctrica', 'FIE'),
    ('LIEM', 'Licenciatura en Ingeniería Electromecánica', 'FIE'),
    ('LILCS', 'Licenciatura en Ingeniería Logística y Cadena de Suministro', 'FII'),
    ('LIMI', 'Licenciatura en Ingeniería Mecánica Industrial', 'FII'),
    ('LIA', 'Licenciatura en Ingeniería Aeronáutica', 'FIM'),
    ('LCS', 'Licenciatura en Ciberseguridad', 'FISC'),
    ('LDGS', 'Licenciatura en Desarrollo y Gestión de Software', 'FISC'),
]

ANIOS = [1, 2, 3, 4, 5]

# Malla real y completa: Desarrollo y Gestión de Software (M-2024)
# tupla: (codigo, nombre, anio, periodo_tipo, horas_clase, horas_lab,
#         creditos, fundamental, laboratorio_pagado, prerequisitos[], requisito_avance)
SEM1, SEM2, VER = 'primer_semestre', 'segundo_semestre', 'verano'

ASIGNATURAS_LDGS = [
    ('8353', 'Tecnología de Información y Comunicación', 1, SEM1, 3, 2, 4, True, True, [], ''),
    ('8392', 'Desarrollo de Software I', 1, SEM1, 3, 2, 4, True, False, [], ''),
    ('1472', 'Fundamentos de Matemática I', 1, SEM1, 3, 2, 4, False, False, [], ''),
    ('1487', 'Inglés I', 1, SEM1, 2, 1, 2, False, False, [], ''),
    ('1488', 'Comunicación Oral y Escrita', 1, SEM1, 2, 1, 2, False, False, [], ''),
    ('1473', 'Desarrollo Personal', 1, SEM1, 2, 1, 2, False, False, [], ''),

    ('0599', 'Trabajo en Equipo y Liderazgo', 1, SEM2, 3, 0, 3, False, False, ['1473'], ''),
    ('1474', 'Fundamentos de Matemática II', 1, SEM2, 3, 2, 4, False, False, ['1472'], ''),
    ('8393', 'Desarrollo de Software II', 1, SEM2, 3, 2, 4, True, True, ['8392'], ''),
    ('8362', 'Estructura de Datos I', 1, SEM2, 3, 2, 4, False, True, ['8392'], ''),
    ('1489', 'Inglés II', 1, SEM2, 2, 1, 2, False, False, ['1487'], ''),
    ('8398', 'Base de Datos I', 1, SEM2, 3, 2, 4, False, True, ['8353'], ''),

    ('1263', 'Geografía de Panamá', 1, VER, 3, 0, 3, False, False, [], ''),
    ('1475', 'Ética Profesional', 1, VER, 2, 1, 2, False, False, [], ''),

    ('8396', 'Desarrollo de Software III', 2, SEM1, 3, 2, 4, True, True, ['8393', '8398'], ''),
    ('1476', 'Fundamentos de Matemática III', 2, SEM1, 3, 2, 4, False, False, ['1474'], ''),
    ('1477', 'Diseño de Interfaces de Usuario', 2, SEM1, 2, 3, 3, True, True, ['8393'], ''),
    ('8394', 'Estructura de Datos II', 2, SEM1, 3, 2, 4, True, True, ['8362'], ''),
    ('8399', 'Base de Datos II', 2, SEM1, 3, 2, 4, True, True, ['8362', '8398'], ''),

    ('8397', 'Desarrollo de Software IV', 2, SEM2, 3, 2, 4, True, True, ['1477', '8399'], ''),
    ('1478', 'Ingeniería de Software Aplicada I', 2, SEM2, 4, 1, 4, False, True, ['8392'], ''),
    ('8400', 'Desarrollo de Software V', 2, SEM2, 3, 2, 4, True, True, ['1477', '8399'], ''),
    ('1490', 'Estadística y Probabilidad', 2, SEM2, 2, 2, 3, False, True, ['1474'], ''),
    ('8480', 'Organización y Arquitectura de Comp. I', 2, SEM2, 3, 2, 4, False, True, ['8353'], ''),

    ('8011', 'Ecología General', 2, VER, 3, 0, 3, False, False, [], ''),
    ('1274', 'Historia de Panamá', 2, VER, 3, 0, 3, False, False, [], ''),

    ('8375', 'Metodología de la Investigación', 3, SEM1, 3, 0, 3, False, False, ['1490'], ''),
    ('1479', 'Ingeniería de Software Aplicada II', 3, SEM1, 3, 2, 4, True, True, ['1478'], ''),
    ('8401', 'Desarrollo de Software VI', 3, SEM1, 3, 2, 4, True, True, ['8396', '8400'], ''),
    ('8407', 'Desarrollo de Software VII', 3, SEM1, 3, 2, 4, True, True, ['8400'], ''),
    ('1491', 'Contabilidad General', 3, SEM1, 2, 2, 3, False, False, [], ''),

    ('8408', 'Desarrollo de Software VIII', 3, SEM2, 3, 2, 4, True, True, ['8407'], ''),
    ('8410', 'Redes de Computadoras', 3, SEM2, 3, 2, 4, False, True, ['8480'], ''),
    ('1480', 'Ingeniería de Software Aplicada III', 3, SEM2, 2, 3, 3, True, True, ['1479'], ''),
    ('1481', 'Sistemas Operativos', 3, SEM2, 2, 4, 4, False, True, ['8480'], ''),
    ('1482', 'Legislación Laboral e Informática', 3, SEM2, 2, 1, 2, False, False, [], ''),

    ('1483', 'Práctica Laboral en Desarrollo de Softw.', 3, VER, 2, 3, 3, True, False, [],
        'Haber aprobado tercer año'),

    ('1484', 'Innovación y Emprendimiento', 4, SEM1, 3, 0, 3, False, False, [], ''),
    ('0756', 'Tópicos Especiales I', 4, SEM1, 2, 2, 3, True, True, [], ''),
    ('1493', 'Desarrollo de Software IX', 4, SEM1, 2, 4, 4, True, True, [], 'Haber aprobado tercer año'),
    ('1485', 'Seguridad en el Desarrollo de Software', 4, SEM1, 2, 3, 3, True, True, [], 'Haber aprobado tercer año'),
    ('1486', 'Ingeniería de Software Aplicada IV', 4, SEM1, 2, 3, 3, True, True, [], 'Haber aprobado tercer año'),
    ('8415', 'Trabajo de Graduación I', 4, SEM1, 1, 4, 3, True, False, [], 'Haber aprobado tercer año'),

    ('0760', 'Tópicos Especiales II', 4, SEM2, 2, 2, 3, True, True, [], 'Haber aprobado tercer año'),
    ('8469', 'Gerencia de Proyectos Informáticos', 4, SEM2, 3, 2, 4, True, True, ['1486'], ''),
    ('1494', 'Sistemas de Información Gerencial', 4, SEM2, 3, 2, 4, True, True, [], 'Haber aprobado tercer año'),
    ('8729', 'Gerencia de Recursos Tecn. de Inf. y Com.', 4, SEM2, 4, 1, 4, False, False, [], 'Haber aprobado tercer año'),
    ('8402', 'Administración Financiera', 4, SEM2, 3, 1, 3, False, False, [], 'Haber aprobado tercer año'),
    ('8420', 'Trabajo de Graduación II', 4, SEM2, 1, 4, 3, True, False, [], 'Cursar el último año'),
]


def seed_datos_reales(apps, schema_editor):
    Facultad = apps.get_model('facultades', 'Facultad')
    Carrera = apps.get_model('academico', 'Carrera')
    Anio = apps.get_model('academico', 'Anio')
    Asignatura = apps.get_model('academico', 'Asignatura')

    facultades_creadas = {}
    for codigo, nombre in FACULTADES:
        fac, _ = Facultad.objects.get_or_create(codigo=codigo, defaults={'nombre': nombre})
        facultades_creadas[codigo] = fac

    carreras_creadas = {}
    for codigo, nombre, cod_facultad in CARRERAS:
        carrera, _ = Carrera.objects.get_or_create(
            codigo=codigo,
            defaults={'nombre': nombre, 'facultad': facultades_creadas[cod_facultad]}
        )
        carreras_creadas[codigo] = carrera

    anios_creados = {}
    for numero in ANIOS:
        anio, _ = Anio.objects.get_or_create(numero=numero)
        anios_creados[numero] = anio

    carrera_ldgs = carreras_creadas['LDGS']

    # Primera pasada: crear todas las asignaturas de la malla bandera (sin prerrequisitos)
    asignaturas_creadas = {}
    for (codigo, nombre, anio_num, periodo_tipo, h_clase, h_lab, creditos,
         fundamental, lab_pagado, prereqs, requisito_avance) in ASIGNATURAS_LDGS:
        asignatura, _ = Asignatura.objects.get_or_create(
            codigo=codigo,
            defaults={
                'nombre': nombre,
                'carrera': carrera_ldgs,
                'anio': anios_creados[anio_num],
                'creditos': creditos,
                'horas_clase': h_clase,
                'horas_laboratorio': h_lab,
                'requiere_pago_laboratorio': lab_pagado,
                'es_fundamental': fundamental,
                'periodo_tipo': periodo_tipo,
                'requisito_avance_texto': requisito_avance,
            }
        )
        asignaturas_creadas[codigo] = asignatura

    # Segunda pasada: conectar prerrequisitos reales (multi-código donde el plan lo exige)
    for (codigo, *_resto, prereqs, _requisito) in ASIGNATURAS_LDGS:
        if not prereqs:
            continue
        asignatura = asignaturas_creadas[codigo]
        for cod_prereq in prereqs:
            if cod_prereq in asignaturas_creadas:
                asignatura.prerequisitos.add(asignaturas_creadas[cod_prereq])


def unseed_datos_reales(apps, schema_editor):
    Asignatura = apps.get_model('academico', 'Asignatura')
    Carrera = apps.get_model('academico', 'Carrera')
    Facultad = apps.get_model('facultades', 'Facultad')

    Asignatura.objects.filter(codigo__in=[a[0] for a in ASIGNATURAS_LDGS]).delete()
    Carrera.objects.filter(codigo__in=[c[0] for c in CARRERAS]).delete()
    Facultad.objects.filter(codigo__in=[f[0] for f in FACULTADES]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('academico', '0004_campos_plan_estudio_utp'),
        ('facultades', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_datos_reales, unseed_datos_reales),
    ]
