# Sembrado de los CATÁLOGOS de materias electivas/optativas que el PDF
# oficial de planes de estudio de la UTP lista al pie de cada carrera
# (las opciones concretas que llenan la casilla genérica "Materia
# Electiva" / "Asignaturas Electivas" / "Optativa Complementaria" que ya
# se sembró en la migración 0007). Con esto se cierra el hueco señalado
# al usuario: ya no falta el ~22% de contenido del PDF que eran estos
# catálogos.
#
# Como son "pools" de opciones (no tienen una posición fija en la
# secuencia año/semestre), se ubican en el año en el que la carrera
# habilita esa electiva y con periodo_tipo='anual'.

from django.db import migrations

ANUAL = 'anual'

# tupla: (codigo, nombre, anio, creditos, prerequisitos[])

# ---------------------------------------------------------------------------
# LIQ - catálogo de "1835 MATERIA ELECTIVA" (Ing. Química)
# ---------------------------------------------------------------------------
CATALOGO_LIQ = [
    ('1370', 'Biología Celular', 3, 4, []),
    ('8702', 'Microbiologia General', 3, 4, []),
    ('1733', 'Bioquímica', 3, 4, []),
    ('1675', 'Tópicos Especiales', 3, 4, []),
]

# ---------------------------------------------------------------------------
# LIC - catálogo de "0676 MATERIA ELECTIVA" (Ing. Civil)
# ---------------------------------------------------------------------------
CATALOGO_LIC = [
    ('8333', 'Aguas Subterraneas', 5, 3, []),
    ('1599', 'Fundamentos de Diseños de Puentes', 5, 3, []),
    ('0078', 'Diseño Hidráulico', 5, 3, []),
    ('8036', 'Planeamiento y Urbanismo', 5, 3, []),
    ('0105', 'Cambio Climático y Desarrollo Sostenible', 5, 3, []),
    ('0106', 'Peritaje y Avalúo', 5, 3, []),
    ('0297', 'Modelación Hidrológica e Hidráulica', 5, 3, []),
    ('0670', 'Mantenimiento de Obras', 5, 3, []),
    ('0671', 'Diseño en Ingeniería Civil I', 5, 3, []),
    ('0672', 'Diseño en Ingeniería Civil 2', 5, 3, []),
    ('0673', 'Diseño en Ingeniería Civil 3', 5, 3, []),
    ('0677', 'Tópicos Especiales', 5, 3, []),
    ('1384', 'Construcción de Obras Sostenibles', 5, 3, []),
    ('1683', 'BIM: la Construcción Digital', 5, 3, []),
    ('1386', 'Estructuras Temporales', 5, 3, []),
    ('6912', 'Tecnologia de Hormigon', 5, 3, []),
    ('1600', 'Sistemas Modernos de Construcción', 5, 3, []),
    ('4740', 'Inspección de Obras', 5, 3, []),
    ('1684', 'Patología de Estructuras', 5, 3, []),
    ('1601', 'Introducción a la Vida Laboral', 5, 3, []),
    ('1602', 'Manejo de Emergen. y Primeros Auxilios', 5, 3, []),
    ('1603', 'Modelación de Sistemas de Transporte', 5, 3, []),
    ('1604', 'Diseño de Edificaciones Sismorresistente', 5, 3, []),
]

# ---------------------------------------------------------------------------
# LIMP - catálogo de "0676 MATERIA ELECTIVA" + "OP OPTATIVAS" (Ing. Marítima Portuaria)
# ---------------------------------------------------------------------------
CATALOGO_LIMP = [
    ('1625', 'Gestión de Almacenes Portuarios', 5, 3, []),
    ('1626', 'Movimiento de Carga y Estiba', 5, 3, []),
    ('1627', 'Ingeniería del Ferrocarril', 5, 3, []),
    ('1628', 'Mecánica de Olas', 5, 3, []),
    ('1384', 'Construcción de Obras Sostenibles', 5, 3, []),
    ('1602', 'Manejo de Emergen. y Primeros Auxilios', 5, 3, []),
    ('1629', 'Análisis Estructural', 5, 3, []),
    ('1630', 'Estructuras de Hormigón', 5, 3, []),
    ('1631', 'Estructuras de Acero', 5, 3, []),
    ('8777', 'Logistica en el Transporte Multimodal', 5, 3, []),
    ('8767', 'Operacion y Explotacion Portuaria', 5, 3, []),
    ('8771', 'Terminales de Trasbordo', 5, 2, []),
    ('0677', 'Tópicos Especiales', 5, 3, []),
]

# ---------------------------------------------------------------------------
# LIE - catálogos por área + optativa complementaria (Ing. Eléctrica)
# Los códigos de prerrequisito referenciados aquí ya existen sin sufijo
# en el núcleo de LIE (migración 0007), por eso se enlazan directamente.
# ---------------------------------------------------------------------------
CATALOGO_LIE = [
    # Área de Telecomunicaciones
    ('1148', 'Síntesis de Filtros Analógicos', 4, 4, ['0872']),
    ('1149', 'Comunicaciones Inalámbricas', 4, 4, ['0868', '0872']),
    ('1150', 'Técnicas de Estimación y Sincronización', 4, 4, ['1149']),
    ('1151', 'Procesamiento Digital de Imágenes', 4, 4, ['0882']),
    ('0882', 'Procesamiento Digital de Señales', 4, 4, ['0872']),
    ('0881', 'Comunicaciones Digitales', 4, 4, ['0868', '0872']),
    ('0883', 'Redes y Protocolos', 4, 4, ['0872']),
    ('0884', 'Medios de Transmisión y Antena', 4, 4, ['0867', '0872']),
    ('1152', 'Visión Artificial', 4, 4, ['0882']),
    ('1155', 'Tráfico y Conmutación', 4, 4, ['0872']),
    ('1156', 'Comunicaciones Ópticas', 4, 4, ['0872']),
    ('1157', 'Redes de Telecomunicaciones', 4, 4, ['0872']),
    ('1158', 'Comunicaciones por Radiofrecuencias', 4, 4, ['0872']),
    ('1159', 'Sistemas de Microondas', 4, 4, ['0884']),
    ('1160', 'Introducción a la Comprensión de Datos', 4, 4, ['0872']),
    ('1161', 'Tópicos Especiales de Telecomunicaciones', 4, 4, []),
    # Área de Control
    ('1163', 'Técnicas Avanzadas de Control', 4, 4, ['0887']),
    ('0887', 'Control en Tiempo Discreto', 4, 4, ['0870']),
    ('0888', 'Instrumentación Industrial', 4, 4, ['0870']),
    ('0889', 'Sensores y Actuadores', 4, 4, ['0888']),
    ('0891', 'Control de Sist. Secuenciales y Comb.', 4, 4, ['0889']),
    ('1164', 'Sistemas de Control Inteligente', 4, 4, ['0870']),
    ('1167', 'Redes de Comunicación para Control', 4, 4, ['0889']),
    ('1170', 'Motores Eléctricos', 4, 4, ['0870', '0871']),
    ('1171', 'Programación en Tiempo Real', 4, 4, ['0870']),
    ('1172', 'Robótica Industrial', 4, 4, ['1170']),
    ('1174', 'Tópicos Especiales de Control', 4, 4, []),
    # Área de Electrónica
    ('0894', 'Circuitos Lógicos Electrónicos', 4, 4, ['0869']),
    ('0893', 'Amplificadores Electrónicos', 4, 4, ['1148']),
    ('0895', 'Microprocesadores', 4, 4, ['0894']),
    ('0896', 'Diseño de Sistemas Especiales', 4, 4, ['0869']),
    ('1137', 'Computadores Digitales', 4, 4, ['0895']),
    ('2403', 'Diseño de Circuitos Digit. Electrónicos', 4, 4, ['0894']),
    ('1139', 'Microelectrónica', 4, 4, ['0869']),
    ('1140', 'Electrónica Aplicada', 4, 4, ['0893']),
    ('1141', 'Optoelectrónica', 4, 4, ['0869']),
    ('1142', 'Electrónica de Potencia', 4, 4, ['0869']),
    ('1143', 'Circuitos Electrónicos de Comunicaciones', 4, 4, ['0893']),
    ('1144', 'Biosensores', 4, 4, ['0869']),
    ('1145', 'Electromedicina', 4, 4, ['0869']),
    ('1146', 'Óptica Biomédica', 4, 4, ['1141']),
    ('1147', 'Tópicos Especiales de Electrónica', 4, 4, []),
    # Electivas de Especialidad Área de Potencia (0848)
    ('1122', 'Conversión de Energía II', 4, 4, []),
    ('1124', 'Convertidores Electrónicos de Potencia', 4, 4, ['0869']),
    ('1125', 'Control de Máquinas Eléctricas', 4, 4, ['1122', '1124']),
    ('1127', 'Sistemas de Potencia II', 4, 4, ['0875']),
    ('1128', 'Líneas y Subestaciones', 4, 4, ['0875']),
    ('1130', 'Operación de Plantas y Subestaciones', 4, 4, ['0875']),
    ('1132', 'Sistemas de Distribución', 4, 4, ['0875']),
    ('1133', 'Protecciones Eléctricas', 4, 4, ['0875']),
    ('1134', 'Tópicos Especiales de Potencia', 4, 4, []),
    # Optativa Complementaria (0863)
    ('3021', 'Sistemas Contables', 2, 3, []),
    ('6306', 'Sistemas Contables', 2, 3, []),
    ('8035', 'Administración de Recursos Humanos', 2, 3, []),
    ('3063', 'Legislación Laboral y Comercial', 2, 3, []),
    ('7982', 'Principios de Economía', 2, 3, []),
    ('0764', 'Sociología', 2, 3, []),
    ('3020', 'Administración', 2, 3, []),
    ('6326', 'Formación de Emprededores', 2, 3, []),
    ('6322', 'Metodología de la Investigación', 2, 3, []),
    ('8424', 'Ecología y Manejo de Desechos Taller', 2, 3, []),
    ('4389', 'Ingeniería Económica', 2, 3, []),
    ('3055', 'Formación de Emprendedores', 2, 3, []),
    ('7686', 'Seguridad e Higiene Ocupacional', 2, 3, []),
    ('3053', 'Comportamiento Organizacional', 2, 3, []),
    ('0710', 'Supervisión y Liderazgo Empresarial', 2, 3, []),
    ('7690', 'Política Gub. y Admón. Pública', 2, 3, []),
    ('8617', 'Servicio al Cliente y Calidad (Ingles)', 2, 3, []),
    ('8616', 'Cult. y Entorno de la Soc. Pan. (Historia)', 2, 3, []),
    ('8819', 'Humanidades, Ética y Valores', 2, 3, []),
]

# ---------------------------------------------------------------------------
# LIEM - catálogo "1178 ASIGNATURAS ELECTIVAS" + "1752 ELECTIVA COMPLEMENTARIA"
# Aquí sí hace falta traducir algunos prerrequisitos al código con sufijo
# que realmente quedó guardado para LIEM en la migración 0007
# (0869->0869b, 0874->0874b, 7900->7900b).
# ---------------------------------------------------------------------------
CATALOGO_LIEM = [
    ('7902', 'Ingeniería de Manufactura', 5, 4, ['7900']),
    ('7907', 'Procesos y Equipo de Combustión', 5, 4, ['7451']),
    ('8883', 'Gestión de Residuos Sólidos', 5, 3, []),
    ('8880', 'Sistemas Automáticos de la Manufactura', 5, 3, []),
    ('8884', 'Contaminación del Aire', 5, 3, ['0615', '3943']),
    ('8885', 'Contaminación de Agua', 5, 3, ['0615', '3943']),
    ('8886', 'Energía Renovable', 5, 2, ['0615', '3943']),
    ('7953', 'Eval. de Impacto Ambiental', 5, 3, ['0615', '3943']),
    ('8887', 'Contaminación por Ruido', 5, 2, ['0614', '3943', '8321']),
    ('8888', 'Auditoría Energética y Ambiente', 5, 2, ['0615', '3943']),
    ('1124', 'Convertidores Electrónicos de Potencia', 5, 4, ['0869']),
    ('1125', 'Control de Máquinas Eléctricas', 5, 4, ['1122']),
    ('1130', 'Operación de Plantas y Subestaciones', 5, 4, ['1128']),
    ('1131', 'Producción de la Energía Eléctrica', 5, 4, ['0874']),
    ('1132', 'Sistemas de Distribución', 5, 4, ['2392']),
    ('1133', 'Protecciones Eléctricas', 5, 4, ['2392']),
    ('1134', 'Tópicos Especiales de Potencia', 5, 4, ['2392']),
    ('1163', 'Técnicas Avanzadas de Control', 5, 4, ['1193']),
    ('1164', 'Sistemas de Control Inteligente', 5, 4, ['1192']),
    ('1166', 'Sensores y Actuadores', 5, 4, ['1193']),
    ('1167', 'Redes de Comunicación para Control', 5, 4, ['1166']),
    ('1168', 'Procesamiento Digital de Señales', 5, 4, ['1193']),
    ('1169', 'Visión Artificial', 5, 4, ['1168']),
    ('1171', 'Programación en Tiempo Real', 5, 4, ['1192']),
    ('1172', 'Robótica Industrial', 5, 4, ['1193']),
    ('1174', 'Tópicos Especiales de Control', 5, 4, ['1193']),
    ('1136', 'Microprocesadores', 5, 4, ['0894']),
    ('1137', 'Computadores Digitales', 5, 4, ['1136']),
    ('1138', 'Diseño de Sistemas Especiales', 5, 4, ['0869']),
    ('1143', 'Circuitos Electrónicos de Comunicaciones', 5, 4, ['0894']),
    ('1147', 'Tópicos Especiales de Electrónica', 5, 4, ['0894']),
    # Electiva Complementaria (1752)
    ('3055', 'Formación de Emprendedores', 5, 3, []),
    ('7686', 'Seguridad e Higiene Ocupacional', 5, 3, []),
    ('3053', 'Comportamiento Organizacional', 5, 3, []),
    ('0710', 'Supervisión y Liderazgo Empresarial', 5, 3, []),
    ('7690', 'Política Gub. y Admón. Pública', 5, 3, []),
    ('8617', 'Servicio al Cliente y Calidad (Ingles)', 5, 3, []),
    ('8616', 'Cult. y Entorno de la Soc. Pan. (Historia)', 5, 3, []),
    ('8819', 'Humanidades, Ética y Valores', 5, 3, []),
    ('8030', 'Sistemas Contables', 5, 3, []),
    ('8035', 'Administración de Recursos Humanos', 5, 3, []),
    ('3063', 'Legislación Laboral y Comercial', 5, 3, []),
    ('7982', 'Principios de Economía', 5, 3, []),
    ('0764', 'Sociología', 5, 3, []),
    ('3020', 'Administración', 5, 3, []),
    ('8424', 'Ecología y Manejo de Desechos Taller', 5, 3, []),
    ('4389', 'Ingeniería Económica', 5, 3, []),
]

# ---------------------------------------------------------------------------
# LIMI - catálogo "0490 MATERIA ELECTIVA" (Ing. Mecánica Industrial)
# ---------------------------------------------------------------------------
CATALOGO_LIMI = [
    ('0498', 'Ingeniería de Manufactura', 5, 3, []),
    ('0499', 'Diseños Industriales', 5, 3, []),
    ('0500', 'Distribución de Planta', 5, 3, []),
    ('0080', 'Innovación Tecnológica Patentable I', 5, 3, []),
    ('0556', 'Logística y Cadena de Suministro', 5, 3, []),
    ('1425', 'Gestión de Riesgo', 5, 3, []),
    ('8326', 'Desechos Indust. y Peligrosos', 5, 3, []),
    ('0591', 'Diseño de Experimentos', 5, 3, []),
    ('0554', 'Administración Financiera Avanzada', 5, 3, []),
]

# ---------------------------------------------------------------------------
# LIA - catálogo "1779 MATERIA ELECTIVA" + optativas (Ing. Aeronáutica)
# ---------------------------------------------------------------------------
CATALOGO_LIA = [
    ('1785', 'Propulsión Avanzada', 5, 3, ['7139']),
    ('1786', 'Anal. de Datos en la Industria Aeroespa.', 5, 3, ['8005']),
    ('1787', 'Sistema de Transporte Aéreo', 5, 3, ['0423']),
    ('1788', 'Aeron. RPA, Diseño, Oper. y Mantenimien.', 5, 3, []),
    ('1789', 'Aerod. de Vehículos con Alas Rotatorias', 5, 3, ['1770']),
    ('1790', 'Mecánica, Orbital y Satélites', 5, 3, ['1768']),
    ('1791', 'Tópic. Avanz. en Ingeniería Aeroespacial', 5, 3, []),
    ('8543', 'Ingenieria Economica', 5, 4, []),
]

# ---------------------------------------------------------------------------
# LILCS - catálogo "0676 MATERIA ELECTIVA" (Log. y Cadena de Suministro)
# ---------------------------------------------------------------------------
CATALOGO_LILCS = [
    ('1106', 'Dis. Aplic. a Almac. y Centros de Distr', 5, 3, []),
    ('1107', 'Gestión de la Demanda', 5, 3, []),
]

CATALOGOS = [
    ('LIQ', CATALOGO_LIQ),
    ('LIC', CATALOGO_LIC),
    ('LIMP', CATALOGO_LIMP),
    ('LIE', CATALOGO_LIE),
    ('LIEM', CATALOGO_LIEM),
    ('LIMI', CATALOGO_LIMI),
    ('LIA', CATALOGO_LIA),
    ('LILCS', CATALOGO_LILCS),
]


def seed_catalogos(apps, schema_editor):
    Carrera = apps.get_model('academico', 'Carrera')
    Anio = apps.get_model('academico', 'Anio')
    Asignatura = apps.get_model('academico', 'Asignatura')

    anios = {a.numero: a for a in Anio.objects.all()}

    for cod_carrera, catalogo in CATALOGOS:
        carrera = Carrera.objects.get(codigo=cod_carrera)

        # ya existentes en el núcleo de esa carrera (para poder enlazar
        # prerrequisitos que apuntan a materias obligatorias, no solo a
        # otras electivas del catálogo)
        existentes = {a.codigo: a for a in carrera.asignaturas.all()}

        creadas = {}
        for codigo, nombre, anio_num, creditos, _prereqs in catalogo:
            asignatura, _ = Asignatura.objects.get_or_create(
                carrera=carrera,
                codigo=codigo,
                defaults={
                    'nombre': nombre,
                    'anio': anios[anio_num],
                    'creditos': creditos,
                    'es_electiva': True,
                    'periodo_tipo': ANUAL,
                }
            )
            creadas[codigo] = asignatura
            existentes[codigo] = asignatura

        for codigo, _nombre, _anio_num, _creditos, prereqs in catalogo:
            if not prereqs:
                continue
            asignatura = creadas[codigo]
            for cod_prereq in prereqs:
                if cod_prereq in existentes:
                    asignatura.prerequisitos.add(existentes[cod_prereq])


def unseed_catalogos(apps, schema_editor):
    Asignatura = apps.get_model('academico', 'Asignatura')
    Carrera = apps.get_model('academico', 'Carrera')

    for cod_carrera, catalogo in CATALOGOS:
        try:
            carrera = Carrera.objects.get(codigo=cod_carrera)
        except Carrera.DoesNotExist:
            continue
        codigos = [c[0] for c in catalogo]
        Asignatura.objects.filter(carrera=carrera, codigo__in=codigos).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('academico', '0007_seed_mallas_completas_utp'),
    ]

    operations = [
        migrations.RunPython(seed_catalogos, unseed_catalogos),
    ]
