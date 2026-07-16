# Sembrado de las mallas curriculares COMPLETAS y reales de las 10 carreras
# restantes de la UTP, tomadas del PDF oficial de Planes de Estudio
# (Secretaría General, FUTP-SG-JRHA-04-1) suministrado por el usuario.
#
# Junto con la migración 0005 (que ya sembró la malla de Desarrollo y
# Gestión de Software), esto deja las 11 carreras reales de la UTP con
# su malla curricular completa: asignaturas, créditos, horas de
# clase/laboratorio, si son fundamentales (**) o electivas (EE/OP), si el
# laboratorio se paga ($$), prerrequisitos reales por código, y
# requisitos de avance de año quando el plan no exige una asignatura
# específica sino haber cursado/aprobado cierto año (columna
# "REQUISITOS" cuando dice p.ej. "CURSAR TERCER AÑO").
#
# NOTA IMPORTANTE: no se transcriben aquí los catálogos de materias
# optativas/electivas "de bolsa" (p.ej. la lista larga de opciones bajo
# "0676 MATERIA ELECTIVA" o "0863 OPTATIVA COMPLEMENTARIA"), solo la
# malla obligatoria con su casilla de electiva genérica, para no arriesgar
# errores de transcripción en cientos de materias optativas. Se puede
# repetir el mismo patrón usando el PDF si se quiere cargar cada catálogo.
#
# NOTA DE LIMPIEZA DE CÓDIGOS (corregido posteriormente): cuando esta
# migración se escribió, el modelo Asignatura todavía exigía "codigo"
# único en TODA la base de datos, no solo dentro de cada carrera. Como
# muchas materias (Cálculo I, Física I, Historia de Panamá, etc.) se
# repiten en varias carreras con el mismo código real de la UTP, se les
# agregó un sufijo de letra falso (7987b, 8319d, ...) solo para evitar el
# choque de unicidad. La migración 0006 cambió la restricción a
# "único por carrera" (UniqueConstraint carrera+codigo), lo cual vuelve
# innecesarios esos sufijos, y ya se eliminaron: cada asignatura usa aquí
# su código real de la UTP.
#
# La única excepción son los códigos que el propio PDF repite MÁS DE UNA
# VEZ dentro de la malla de una misma carrera (p.ej. "0676 MATERIA
# ELECTIVA" aparece 4 veces en la malla de Ing. Civil, "0863 OPTATIVA
# COMPLEMENTARIA" varias veces en Ing. Eléctrica, "1835 MATERIA ELECTIVA"
# dos veces en Ing. Química). En esos casos el sufijo de letra SÍ sigue
# siendo necesario -no es un error de transcripción-, porque la base de
# datos necesita una fila distinta por cada casilla del plan aunque el
# código impreso en el PDF sea el mismo.

from django.db import migrations

SEM1, SEM2, VER = 'primer_semestre', 'segundo_semestre', 'verano'

# tupla: (codigo, nombre, anio, periodo_tipo, horas_clase, horas_lab,
#         creditos, fundamental, electiva, laboratorio_pagado,
#         prerequisitos[], requisito_avance)

# ---------------------------------------------------------------------------
# FCT - Licenciatura en Ingeniería Química 2025
# ---------------------------------------------------------------------------
ASIGNATURAS_LIQ = [
    ('7987', 'Cálculo I', 1, SEM1, 5, 0, 5, False, False, False, [], ''),
    ('8319', 'Física I (Mecánica)', 1, SEM1, 4, 2, 5, False, False, True, [], ''),
    ('1547', 'Química I', 1, SEM1, 3, 3, 4, False, False, True, [], ''),
    ('8355', 'Inglés I', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('1548', 'Dibujo I', 1, SEM1, 2, 4, 4, False, False, False, [], ''),
    ('0741', 'Desarrollo Lógico y Algorítmos', 1, SEM1, 3, 2, 4, False, False, False, [], ''),
    ('8360', 'Comunicación Oral y Escrita', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('1403', 'Geografía de Panamá', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('7988', 'Cálculo II', 1, SEM1, 5, 0, 5, False, False, False, ['7987'], ''),
    ('8322', 'Cálculo III', 1, SEM1, 4, 0, 4, False, False, False, ['7987'], ''),
    ('8320', 'Física II (Electricidad y Magnetismo)', 1, SEM1, 4, 2, 5, False, False, True, ['8319'], ''),
    ('8403', 'Ingles II', 1, SEM1, 3, 0, 3, False, False, False, ['8355'], ''),

    ('1834', 'Introducción a la Ingeniería Química', 1, VER, 3, 0, 3, True, False, False, [], ''),
    ('8009', 'Fisica III (Optica, Ondas y Calor)', 1, VER, 3, 2, 4, False, False, True, ['8320'], ''),

    ('1731', 'Química Aplicada', 2, SEM1, 4, 3, 5, False, False, True, ['1547'], ''),
    ('1302', 'Quìmica Analìtica', 2, SEM1, 4, 3, 5, False, False, True, ['1547'], ''),
    ('0709', 'Ecuaciones Diferenciales Ordinarias', 2, SEM1, 5, 0, 5, False, False, False, ['7988'], ''),
    ('7724', 'Mecánica', 2, SEM1, 4, 1, 4, False, False, False, ['7988'], ''),
    ('1835a', 'Materia Electiva', 2, SEM1, 3, 3, 4, False, True, True, [], ''),

    ('8703', 'Química Orgánica', 2, SEM2, 3, 3, 4, False, False, True, ['1731'], ''),
    ('8704', 'Fisicoquimica', 2, SEM2, 3, 3, 4, False, False, True, ['1731'], ''),
    ('8321', 'Matemática Superiores para Ing.', 2, SEM2, 5, 0, 5, False, False, False, ['0709'], ''),
    ('8010', 'Métodos Numéricos', 2, SEM2, 3, 1, 3, False, False, False, ['0709'], ''),
    ('1549', 'Ambiente y Sostenibilidad', 2, SEM2, 3, 0, 3, False, False, False, [], ''),
    ('1407', 'Historia de Panamá', 2, SEM2, 3, 0, 3, False, False, False, [], ''),

    ('1836', 'Química Orgánica Avanzada', 3, SEM1, 3, 3, 4, True, False, True, ['8703'], ''),
    ('1751', 'Introducción a los Procesos Químicos', 3, SEM1, 4, 1, 4, True, False, False, ['8704'], ''),
    ('1837', 'Termodinámica Química', 3, SEM1, 3, 2, 4, True, False, True, ['8704'], ''),
    ('1838', 'Fenómenos de Transporte I (Fluidos)', 3, SEM1, 4, 3, 5, True, False, True, ['7724'], ''),
    ('8623', 'Metodología de la Investigación', 3, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('1835b', 'Materia Electiva', 3, SEM1, 3, 3, 4, False, True, True, [], ''),

    ('1839', 'Fenómenos de Transporte II (Transf. Cal)', 3, SEM2, 4, 3, 5, True, False, True, ['1838'], ''),
    ('8005', 'Probabilidad y Estadistica', 3, SEM2, 3, 0, 3, False, False, False, ['7988'], ''),
    ('4389', 'Ingeniería Económica', 3, SEM2, 3, 0, 3, False, False, False, [], ''),
    ('1840', 'Química de los Materiales', 3, SEM2, 3, 2, 4, True, False, False, ['1731'], ''),
    ('1841', 'Sistemas Electromecánicos', 3, SEM2, 3, 0, 3, False, False, False, ['8009'], ''),

    ('1842', 'Pasantía I', 3, VER, 1, 0, 1, False, False, False, [], ''),

    ('1738', 'Transferencia de Masa', 4, SEM1, 4, 3, 5, True, False, True, ['1839'], ''),
    ('1858', 'Análisis de Procesos Químicos', 4, SEM1, 3, 2, 4, True, False, False, ['1751'], ''),
    ('1843', 'Dinámica y Control de Procesos', 4, SEM1, 3, 2, 4, False, False, False, [], ''),
    ('1844', 'Simulac. y Optimización de Proc. Químic.', 4, SEM1, 2, 2, 3, False, False, False, [], ''),
    ('1845', 'Ingeniería de Reactores I', 4, SEM1, 3, 3, 4, True, False, True, ['1751'], ''),
    ('3067', 'Ética Profesional', 4, SEM1, 2, 0, 2, False, False, False, [], ''),

    ('1846', 'Ingeniería Química', 4, SEM2, 4, 0, 4, True, False, False, ['1738'], ''),
    ('1847', 'Ingeniería de Reactores II', 4, SEM2, 3, 3, 4, True, False, True, ['1845'], ''),
    ('1848', 'Fenómenos de Superficie', 4, SEM2, 4, 0, 4, False, False, False, [], ''),
    ('1849', 'Diseño de Procesos Químicos I', 4, SEM2, 3, 3, 4, False, False, True, ['1751'], ''),
    ('1850', 'Instrumentación en Procesos Químicos', 4, SEM2, 3, 2, 4, False, False, False, ['1844'], ''),
    ('1851', 'Trabajo de Graduacion I', 4, SEM2, 3, 0, 3, False, False, False, [], ''),

    ('1852', 'Pasantía II', 4, VER, 1, 0, 1, False, False, False, [], ''),

    ('1853', 'Diseño de Procesos Químicos II', 5, SEM1, 3, 3, 4, True, False, True, ['1849'], ''),
    ('1854', 'Seguridad e Higiene en Procesos Químicos', 5, SEM1, 3, 0, 3, False, False, False, ['1847'], ''),
    ('1855', 'Diseño de Plantas y Equipos', 5, SEM1, 3, 2, 4, False, False, False, ['1846'], ''),
    ('1856', 'Administración de Operaciones', 5, SEM1, 3, 0, 3, False, False, False, ['1846'], ''),
    ('7699', 'Admón. y Eval. de Proy.', 5, SEM1, 3, 0, 3, False, False, False, ['1849'], ''),
    ('1857', 'Trabajo de Graduacion II', 5, SEM1, 3, 0, 3, False, False, False, [], ''),
]

# ---------------------------------------------------------------------------
# FCT - Licenciatura en Comunicación Ejecutiva Bilingüe
# ---------------------------------------------------------------------------
ASIGNATURAS_LCEB = [
    ('8583', 'Lectura y Redaccion I (Español)', 1, SEM1, 3, 2, 4, False, False, False, [], ''),
    ('8584', 'Ingles Nivel Intermedio', 1, SEM1, 3, 2, 4, True, False, False, [], ''),
    ('8612', 'Geografia Turistica de Panama', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('8586', 'Mecanografia Computarizada', 1, SEM1, 2, 2, 3, True, False, True, [], ''),
    ('8587', 'Matematica Comercial', 1, SEM1, 4, 0, 4, False, False, False, [], ''),
    ('8817', 'Admon. y Preservacion de Documentos', 1, SEM1, 3, 2, 4, False, False, True, [], ''),

    ('8589', 'Lectura y Redaccion II (Español)', 1, SEM2, 3, 2, 4, True, False, False, ['8583'], ''),
    ('8590', 'Conversacion Inglesa I', 1, SEM2, 3, 2, 4, False, False, False, ['8584'], ''),
    ('8604', 'Psicologia General y Empresarial', 1, SEM2, 3, 0, 3, False, False, False, [], ''),
    ('8592', 'Tecnologia de la Informacion I (Ingles)', 1, SEM2, 2, 2, 3, False, False, True, [], ''),
    ('8611', 'Protocolo y Etiqueta', 1, SEM2, 3, 0, 3, False, False, False, [], ''),
    ('8593', 'Matematica Financiera', 1, SEM2, 4, 0, 4, False, False, False, ['8587'], ''),
    ('8011', 'Ecología General', 1, SEM2, 3, 0, 3, False, False, False, [], ''),

    ('8594', 'Redaccion Comercial (Español)', 2, SEM1, 3, 2, 4, True, False, False, ['8589'], ''),
    ('8595', 'Conversacion Inglesa II', 2, SEM1, 3, 2, 4, True, False, False, ['8590'], ''),
    ('8617', 'Servicio al Cliente y Calidad (Ingles)', 2, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('8610', 'Derecho Mercantil y Laboral', 2, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('8598', 'Tecnologia de la Informacion II (Ingles)', 2, SEM1, 2, 2, 3, False, False, True, ['8592'], ''),
    ('8599', 'Contabilidad Basica (Ingles)', 2, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('8819', 'Humanidades, Ética y Valores', 2, SEM1, 3, 0, 3, False, False, False, [], ''),

    ('8613', 'Tecnicas de Expresion Oral (Español)', 2, SEM2, 4, 0, 4, False, False, False, [], ''),
    ('8820', 'Lectura y Redaccion I (Ingles)', 2, SEM2, 5, 0, 5, False, False, False, ['8595'], ''),
    ('8603', 'Finanzas y Banca (Ingles)', 2, SEM2, 4, 0, 4, False, False, False, ['8599'], ''),
    ('8614', 'Tec. de Asistencia Ejecutiva (Ingles)', 2, SEM2, 3, 2, 4, True, False, False, ['8595'], ''),
    ('8618', 'Trafico Internacional', 2, SEM2, 3, 0, 3, True, False, False, ['8610'], ''),
    ('8609', 'Planificacion y Admon. Empresarial', 2, SEM2, 4, 0, 4, True, False, False, [], ''),

    ('8597', 'Estadistica', 3, SEM1, 4, 0, 4, False, False, False, [], ''),
    ('8605', 'Tecnologia de la Inf. III (Ingles)', 3, SEM1, 2, 2, 3, True, False, True, ['8598'], ''),
    ('8821', 'Lectura y Redaccion II (Ingles)', 3, SEM1, 5, 0, 5, True, False, False, ['8820'], ''),
    ('8632', 'Tecnicas de Negociacion', 3, SEM1, 2, 0, 2, False, False, False, [], ''),
    ('8616', 'Cult. y Entorno de la Soc. Pan. (Historia)', 3, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('8622', 'Formacion y Promocion Profesional', 3, SEM1, 4, 0, 4, False, False, False, ['8604'], ''),

    ('8822', 'Comunicacion Ejecutiva (Ingles)', 3, SEM2, 5, 0, 5, False, False, False, ['8821'], ''),
    ('8606', 'Mercadeo y Publicidad (Ingles)', 3, SEM2, 3, 0, 3, False, False, False, ['8597'], ''),
    ('8627', 'Composicion y Estilo (Español)', 3, SEM2, 3, 2, 4, False, False, False, ['8594'], ''),
    ('8630', 'Admon y Supervision de Recursos Humanos', 3, SEM2, 3, 0, 3, False, False, False, ['8622'], ''),
    ('8623', 'Metodología de la Investigación', 3, SEM2, 3, 0, 3, False, False, False, ['8597'], ''),
    ('8626', 'Trabajo de Graduacion I', 3, SEM2, 1, 4, 3, True, False, False, [], ''),

    ('8823', 'Comunicacion Ejecutiva (Español)', 4, SEM1, 4, 0, 4, False, False, False, ['8613'], ''),
    ('8631', 'Relaciones Internacionales', 4, SEM1, 2, 0, 2, False, False, False, [], ''),
    ('8824', 'Traduccion', 4, SEM1, 4, 0, 4, True, False, False, [], ''),
    ('8633', 'Trabajo de Graduacion II', 4, SEM1, 1, 4, 3, True, False, False, ['8626'], ''),
    ('8825', 'Lengua y Cultura Extranjera', 4, SEM1, 4, 0, 4, False, False, False, [], ''),
    ('8615', 'Toma de Decisiones Gerenciales (Ingles)', 4, SEM1, 4, 0, 4, False, False, False, ['8606'], ''),
]

# ---------------------------------------------------------------------------
# FIC - Licenciatura en Ingeniería Civil
# ---------------------------------------------------------------------------
ASIGNATURAS_LIC = [
    ('8360', 'Comunicación Oral y Escrita', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('8355', 'Inglés I', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('7987', 'Cálculo I', 1, SEM1, 5, 0, 5, False, False, False, [], ''),
    ('1547', 'Química I', 1, SEM1, 3, 3, 4, False, False, True, [], ''),
    ('8319', 'Física I (Mecánica)', 1, SEM1, 4, 2, 5, False, False, True, [], ''),
    ('1403', 'Geografía de Panamá', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('8403', 'Ingles II', 1, SEM1, 3, 0, 3, False, False, False, ['8355'], ''),
    ('1548', 'Dibujo I', 1, SEM1, 2, 4, 4, False, False, False, [], ''),
    ('7988', 'Cálculo II', 1, SEM1, 5, 0, 5, False, False, False, ['7987'], ''),
    ('8322', 'Cálculo III', 1, SEM1, 4, 0, 4, False, False, False, ['7987'], ''),
    ('0741', 'Desarrollo Lógico y Algorítmos', 1, SEM1, 3, 2, 4, False, False, False, [], ''),
    ('8320', 'Física II (Electricidad y Magnetismo)', 1, SEM1, 4, 2, 5, False, False, True, ['8319'], ''),

    ('1407', 'Historia de Panamá', 1, VER, 3, 0, 3, False, False, False, [], ''),
    ('8030', 'Sistemas Contables', 1, VER, 3, 0, 3, False, False, False, [], ''),

    ('1549', 'Ambiente y Sostenibilidad', 2, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('1579', 'Topografía', 2, SEM1, 3, 3, 4, False, False, True, [], ''),
    ('1580', 'Métodos Matemáticos para Ingeniería I', 2, SEM1, 4, 0, 4, False, False, False, ['7988', '8322'], ''),
    ('8001', 'Estática', 2, SEM1, 4, 0, 4, True, False, False, ['7988', '8322'], ''),
    ('1680', 'Programación', 2, SEM1, 2, 2, 3, False, False, True, ['0741'], ''),

    ('0071', 'Métodos Estadísticos en Ingeniería', 2, SEM2, 3, 0, 3, False, False, False, [], ''),
    ('1681', 'Modelado Asistido por Computadora', 2, SEM2, 2, 2, 3, False, False, True, ['1548'], ''),
    ('7982', 'Principios de Economía', 2, SEM2, 3, 0, 3, False, False, False, [], ''),
    ('1582', 'Métodos Matemáticos para Ingeniería II', 2, SEM2, 4, 0, 4, False, False, False, ['1580'], ''),
    ('8007', 'Dinámica', 2, SEM2, 4, 0, 4, False, False, False, ['8001'], ''),
    ('1583', 'Mecánica de Cuerpos Deformables I', 2, SEM2, 4, 0, 4, False, False, False, ['8001'], ''),

    ('3067', 'Ética Profesional', 2, VER, 2, 0, 2, False, False, False, [], ''),
    ('1584', 'Práctica de Campo', 2, VER, 1, 6, 3, True, False, True, ['1579'], ''),

    ('1585', 'Mecánica de Cuerpos Deformables II', 3, SEM1, 4, 0, 4, False, False, False, ['1583'], ''),
    ('8013', 'Mecanica de Fluidos', 3, SEM1, 3, 2, 4, False, False, True, ['8007'], ''),
    ('1586', 'Estructuras I', 3, SEM1, 4, 0, 4, False, False, False, ['1583'], ''),
    ('1682', 'Geología Aplicada a Obras Civiles', 3, SEM1, 2, 2, 3, False, False, True, ['1547'], ''),
    ('8623', 'Metodología de la Investigación', 3, SEM1, 3, 0, 3, False, False, False, ['0071'], ''),
    ('8329', 'Elementos de Geomatica', 3, SEM1, 3, 3, 4, False, False, True, ['1579'], ''),

    ('1588', 'Estructuras II', 3, SEM2, 4, 0, 4, True, False, False, ['1586'], ''),
    ('1589', 'Hormigón I', 3, SEM2, 4, 0, 4, True, False, False, ['1586'], ''),
    ('8020', 'Hidraulica', 3, SEM2, 3, 2, 4, True, False, True, ['8013'], ''),
    ('8016', 'Materiales de Constr. y Norm. de Ensayo', 3, SEM2, 3, 2, 4, False, False, True, [], ''),
    ('8744', 'Evaluacion de Proyectos de Obras Civiles', 3, SEM2, 3, 0, 3, False, False, False, ['7982'], ''),
    ('1590', 'Introducción a las Herramientas SIG', 3, SEM2, 2, 2, 3, False, False, True, ['8329'], ''),

    ('0074', 'Inst. Eléctricas y Mec. en Obras Civiles', 3, VER, 3, 0, 3, False, False, False, [], ''),
    ('8039', 'Mediciones Hidrologicas y Ambientales', 3, VER, 1, 2, 2, False, False, True, ['8020'], ''),

    ('0075', 'Modelación de Estructuras', 4, SEM1, 2, 2, 3, False, False, False, ['1588'], ''),
    ('1591', 'Estructuras Metálicas', 4, SEM1, 4, 0, 4, True, False, False, ['1585'], ''),
    ('8026', 'Hidrologia', 4, SEM1, 3, 0, 3, True, False, False, ['8020'], ''),
    ('1592', 'Ingeniería en Transporte I', 4, SEM1, 4, 0, 4, True, False, False, ['8744'], ''),
    ('8028', 'Mecánica de Suelos', 4, SEM1, 3, 2, 4, True, False, True, ['1583'], ''),
    ('0676a', 'Materia Electiva', 4, SEM1, 3, 0, 3, False, True, False, [], ''),

    ('1593', 'Hormigón II', 4, SEM2, 4, 0, 4, True, False, False, ['0075', '1589'], ''),
    ('8032', 'Suministro y Recoleccion de Aguas', 4, SEM2, 4, 0, 4, True, False, False, ['8026'], ''),
    ('1594', 'Ingeniería de Transporte II', 4, SEM2, 4, 0, 4, True, False, False, ['1592'], ''),
    ('1182', 'Métodos y Costos de Construcción', 4, SEM2, 4, 0, 4, True, False, False, ['8016'], ''),
    ('1595', 'Ingeniería Geotécnica', 4, SEM2, 4, 0, 4, True, False, False, ['8028'], ''),
    ('0676b', 'Materia Electiva', 4, SEM2, 3, 0, 3, False, True, False, [], ''),

    ('1596', 'Seguridad de la Construcción', 4, VER, 3, 0, 3, False, False, False, ['1182'], ''),
    ('8051', 'Legislacion de Trabajo', 4, VER, 3, 0, 3, False, False, False, [], ''),
    ('8046', 'Trabajo de Graduacion I', 4, VER, 1, 4, 3, False, False, False, [], ''),

    ('1597', 'Tratamiento de Aguas y Aguas Residuales', 5, SEM1, 4, 0, 4, True, False, False, ['8032'], ''),
    ('1183', 'Planeamiento y Control de Proyectos', 5, SEM1, 4, 0, 4, True, False, False, ['1182'], ''),
    ('1598', 'Evaluación de Impacto Ambiental', 5, SEM1, 3, 0, 3, False, False, False, ['1549'], ''),
    ('0077', 'Control de Calidad en Obras Civiles', 5, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('0676c', 'Materia Electiva', 5, SEM1, 3, 0, 3, False, True, False, [], ''),

    ('0676d', 'Materia Electiva', 5, SEM2, 3, 0, 3, False, True, False, [], ''),
    ('8053', 'Trabajo de Graduacion II', 5, SEM2, 1, 4, 3, False, False, False, [], ''),
]

# ---------------------------------------------------------------------------
# FIC - Licenciatura en Ingeniería Marítima Portuaria
# ---------------------------------------------------------------------------
ASIGNATURAS_LIMP = [
    ('8360', 'Comunicación Oral y Escrita', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('8355', 'Inglés I', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('7987', 'Cálculo I', 1, SEM1, 5, 0, 5, False, False, False, [], ''),
    ('1547', 'Química I', 1, SEM1, 3, 3, 4, False, False, True, [], ''),
    ('8319', 'Física I (Mecánica)', 1, SEM1, 4, 2, 5, False, False, True, [], ''),
    ('1403', 'Geografía de Panamá', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('8403', 'Ingles II', 1, SEM1, 3, 0, 3, False, False, False, ['8355'], ''),
    ('1548', 'Dibujo I', 1, SEM1, 2, 4, 4, False, False, False, [], ''),
    ('7988', 'Cálculo II', 1, SEM1, 5, 0, 5, False, False, False, ['7987'], ''),
    ('8322', 'Cálculo III', 1, SEM1, 4, 0, 4, False, False, False, ['7987'], ''),
    ('0741', 'Desarrollo Lógico y Algorítmos', 1, SEM1, 3, 2, 4, False, False, False, [], ''),
    ('8320', 'Física II (Electricidad y Magnetismo)', 1, SEM1, 4, 2, 5, False, False, True, ['8319'], ''),

    ('1407', 'Historia de Panamá', 1, VER, 3, 0, 3, False, False, False, [], ''),
    ('8030', 'Sistemas Contables', 1, VER, 3, 0, 3, False, False, False, [], ''),

    ('1681', 'Modelado Asistido por Computadora', 2, SEM1, 2, 2, 3, False, False, True, ['1548'], ''),
    ('7982', 'Principios de Economía', 2, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('1580', 'Métodos Matemáticos para Ingeniería I', 2, SEM1, 4, 0, 4, False, False, False, ['7988'], ''),
    ('0071', 'Métodos Estadísticos en Ingeniería', 2, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('8001', 'Estatica', 2, SEM1, 4, 0, 4, True, False, False, ['7988', '8322'], ''),
    ('1680', 'Programación', 2, SEM1, 2, 2, 3, False, False, True, ['0741'], ''),

    ('8623', 'Metodología de la Investigación', 2, SEM2, 3, 0, 3, False, False, False, ['0071'], ''),
    ('1549', 'Ambiente y Sostenibilidad', 2, SEM2, 3, 0, 3, False, False, False, [], ''),
    ('1579', 'Topografía', 2, SEM2, 3, 3, 4, False, False, True, [], ''),
    ('1582', 'Métodos Matemáticos para Ingeniería II', 2, SEM2, 4, 0, 4, False, False, False, ['1580'], ''),
    ('8007', 'Dinamica', 2, SEM2, 4, 0, 4, False, False, False, ['8001'], ''),
    ('1583', 'Mecánica de Cuerpos Deformables I', 2, SEM2, 4, 0, 4, True, False, False, ['8001'], ''),

    ('3067', 'Ética Profesional', 2, VER, 2, 0, 2, False, False, False, [], ''),
    ('1613', 'Int. a las Ciencias Marítimas Portuarias', 2, VER, 2, 0, 2, False, False, False, [], ''),

    ('1682', 'Geología Aplicada a Obras Civiles', 3, SEM1, 2, 2, 3, False, False, True, ['1547'], ''),
    ('8013', 'Mecanica de Fluidos', 3, SEM1, 3, 2, 4, False, False, True, ['8007'], ''),
    ('8329', 'Elementos de Geomatica', 3, SEM1, 3, 3, 4, False, False, True, ['1579'], ''),
    ('8028', 'Mecanica de Suelos', 3, SEM1, 3, 2, 4, False, False, True, [], ''),
    ('8016', 'Materiales de Constr. y Norm. de Ensayo', 3, SEM1, 3, 2, 4, False, False, True, [], ''),
    ('8765', 'Tipologia de la Mercancia', 3, SEM1, 3, 0, 3, False, False, False, [], ''),

    ('1614', 'Oceanografía', 3, SEM2, 3, 0, 3, False, False, False, ['8007'], ''),
    ('1590', 'Introducción a las Herramientas SIG', 3, SEM2, 2, 2, 3, False, False, True, ['8329'], ''),
    ('1615', 'Ingeniería en Sedimentos', 3, SEM2, 3, 0, 3, True, False, False, ['8028'], ''),
    ('1616', 'Teoría y Estructura de Buques', 3, SEM2, 3, 0, 3, False, False, False, ['8013'], ''),
    ('6913', 'Maquinaria y Equipo de Construccion', 3, SEM2, 3, 0, 3, True, False, False, ['8016'], ''),
    ('1617', 'Elementos de Hidrodinámica', 3, SEM2, 3, 0, 3, False, False, False, ['8013'], ''),

    ('1624', 'Hidrografía y Batimetría', 3, VER, 2, 2, 3, False, False, False, [], ''),
    ('0676e', 'Materia Electiva', 3, VER, 3, 0, 3, False, True, False, [], ''),

    ('4740', 'Inspección de Obras', 4, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('1618', 'Geotécnia Marítima I', 4, SEM1, 3, 0, 3, True, False, False, ['8028'], ''),
    ('1619', 'Ingeniería de Dragado', 4, SEM1, 3, 0, 3, True, False, False, ['1615'], ''),
    ('1620', 'Gestión de Costas Inteligente', 4, SEM1, 3, 0, 3, True, False, False, ['1617'], ''),
    ('1182', 'Métodos y Costos de Construcción', 4, SEM1, 4, 0, 4, False, False, False, [], ''),
    ('1621', 'Patología del Acero y Concreto', 4, SEM1, 3, 0, 3, False, False, False, ['8016'], ''),

    ('0676f', 'Materia Electiva', 4, SEM2, 3, 0, 3, False, True, False, [], ''),
    ('1622', 'Geotécnia Marítima II', 4, SEM2, 3, 0, 3, True, False, False, ['1618'], ''),
    ('8762', 'Ingenieria Portuaria I', 4, SEM2, 3, 0, 3, True, False, False, ['1618'], ''),
    ('1379', 'Legislación Laboral y Resol. de Conflic.', 4, SEM2, 3, 0, 3, False, False, False, [], ''),
    ('0670', 'Mantenimiento de Obras', 4, SEM2, 3, 0, 3, True, False, False, ['4740'], ''),
    ('1596', 'Seguridad de la Construcción', 4, SEM2, 3, 0, 3, False, False, False, [], ''),
    ('8782', 'Trabajo de Graduacion I', 4, SEM2, 1, 4, 3, False, False, False, [], ''),

    ('8783', 'Practica de Campo', 4, VER, 1, 12, 5, False, False, False, ['0670', '8762'], ''),

    ('0676g', 'Materia Electiva', 5, SEM1, 3, 0, 3, False, True, False, [], ''),
    ('8768', 'Ingenieria Portuaria II', 5, SEM1, 3, 0, 3, True, False, False, ['8762'], ''),
    ('1623', 'Diseño de Obras de Protección Marítimas', 5, SEM1, 2, 2, 3, True, False, False, ['1622'], ''),
    ('1598', 'Evaluación de Impacto Ambiental', 5, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('1183', 'Planeamiento y Control de Proyectos', 5, SEM1, 4, 0, 4, False, False, False, ['1182'], ''),
    ('8035', 'Administración de Recursos Humanos', 5, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('8784', 'Trabajo de Graduacion II', 5, SEM1, 1, 4, 3, False, False, False, [], ''),
]

# ---------------------------------------------------------------------------
# FIE - Licenciatura en Ingeniería Eléctrica M2024
# ---------------------------------------------------------------------------
ASIGNATURAS_LIE = [
    ('1184', 'Comunicación Oral y Escrita', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('7987', 'Cálculo I', 1, SEM1, 5, 0, 5, False, False, False, [], ''),
    ('7107', 'Química General para Ingenieros', 1, SEM1, 5, 3, 6, False, False, True, [], ''),
    ('8718', 'Tópicos de Geografía e Hist. de Panamá', 1, SEM1, 2, 0, 2, False, False, False, [], ''),
    ('0862', 'Programación', 1, SEM1, 4, 2, 5, False, False, True, [], ''),

    ('8319', 'Física I (Mecánica)', 1, SEM2, 4, 2, 5, False, False, True, ['7987'], ''),
    ('7988', 'Cálculo II', 1, SEM2, 5, 0, 5, False, False, False, ['7987'], ''),
    ('8322', 'Cálculo III', 1, SEM2, 4, 0, 4, False, False, False, ['7987'], ''),
    ('0072', 'Inglés (Oral and Written Communication)', 1, SEM2, 3, 0, 3, False, False, False, [], ''),
    ('7979', 'Dibujo Lineal y Geometría Descriptiva', 1, SEM2, 2, 4, 4, False, False, False, [], ''),
    ('0863a', 'Optativa Complementaria', 1, SEM2, 3, 0, 3, False, True, False, [], ''),

    ('0709', 'Ecuaciones Diferenciales Ordinarias', 2, SEM1, 5, 0, 5, False, False, False, ['7988'], ''),
    ('8320', 'Física II (Electricidad y Magnetismo)', 2, SEM1, 4, 2, 5, False, False, True, ['8319'], ''),
    ('2380', 'Estadística', 2, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('6309', 'Ingenieria Ambiental', 2, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('0863b', 'Optativa Complementaria', 2, SEM1, 3, 0, 3, False, True, False, [], ''),

    ('8321', 'Matemática Superiores para Ing.', 2, SEM2, 5, 0, 5, False, False, False, ['0709'], ''),
    ('0590', 'Circuitos I', 2, SEM2, 5, 2, 6, True, False, True, ['8320'], ''),
    ('0864', 'Teoría Electromagnética I', 2, SEM2, 4, 0, 4, False, False, False, ['8320'], ''),
    ('0865', 'Dinámica de Sistemas Electromecánicos', 2, SEM2, 5, 0, 5, False, False, False, ['8320'], ''),
    ('0866', 'Señales y Sistemas', 2, SEM2, 4, 0, 4, False, False, False, ['0709'], ''),
    ('0863c', 'Optativa Complementaria', 2, SEM2, 3, 0, 3, False, True, False, [], ''),

    ('0867', 'Teoría Electromagnética II', 3, SEM1, 4, 0, 4, False, False, False, ['0864'], ''),
    ('0868', 'Probabilidad y Procesos Aleatorios', 3, SEM1, 4, 0, 4, False, False, False, ['8321'], ''),
    ('0869', 'Fundamentos de Electrónica', 3, SEM1, 4, 3, 5, True, False, True, ['0590'], ''),
    ('0870', 'Fundamentos de Control', 3, SEM1, 4, 2, 5, True, False, True, ['0866'], ''),
    ('0871', 'Fundamentos de Potencia', 3, SEM1, 4, 2, 5, True, False, True, ['0590'], ''),
    ('0872', 'Fundamentos de Telecomunicaciones', 3, SEM1, 4, 3, 5, True, False, True, ['0866'], ''),

    ('0873', 'Tecnología Eléctrica', 3, SEM2, 0, 3, 1, False, False, True, ['0864'], ''),
    ('7512', 'Termodinamica', 3, SEM2, 3, 0, 3, False, False, False, ['8321'], ''),
    ('8442', 'Métodos Numéricos', 3, SEM2, 3, 2, 4, False, False, True, ['0709', '0862'], ''),
    ('0874', 'Conversión de Energía I', 3, SEM2, 3, 3, 4, True, False, True, ['0871'], ''),
    ('0877', 'Producción de la Energía Eléctrica', 3, SEM2, 3, 3, 4, True, False, True, ['0871'], ''),
    ('0863d', 'Optativa Complementaria', 3, SEM2, 3, 0, 3, False, True, False, [], ''),

    ('0876', 'Programación Aplicada a Ing. Eléctrica', 4, SEM1, 4, 2, 5, False, False, True, ['8442'], ''),
    ('7749', 'Ética Profesional', 4, SEM1, 2, 0, 2, False, False, False, [], ''),
    ('0875', 'Sistemas de Potencia I', 4, SEM1, 3, 3, 4, True, False, True, ['0874'], ''),
    ('0878', 'Diseño Eléctrico e Iluminación', 4, SEM1, 4, 0, 4, True, False, False, ['0871'], ''),
    ('0848a', 'Electivas de Esp. Área de Potencia', 4, SEM1, 0, 0, 4, True, True, False, [], ''),
    ('4986', 'Trabajo de Graduacion I', 4, SEM1, 1, 4, 3, True, False, False, [], 'Cursar el último año'),

    ('0880', 'Proyecto de Ingeniería', 4, SEM2, 3, 3, 4, False, False, True, [], 'Cursar último semestre'),
    ('1178a', 'Asignaturas Electivas', 4, SEM2, 0, 0, 4, True, True, False, [], ''),
    ('1178b', 'Asignaturas Electivas', 4, SEM2, 0, 0, 4, False, True, False, [], ''),
    ('0848b', 'Electivas de Esp. Área de Potencia', 4, SEM2, 0, 0, 4, True, True, False, [], ''),
    ('8514', 'Trabajo de Graduacion II', 4, SEM2, 1, 4, 3, True, False, False, [], 'Cursar el último año'),
    ('0863e', 'Optativa Complementaria', 4, SEM2, 3, 0, 3, False, True, False, [], ''),
]

# ---------------------------------------------------------------------------
# FIE - Lic. en Ing. Electromecanica 2025
# ---------------------------------------------------------------------------
ASIGNATURAS_LIEM = [
    ('7987', 'Cálculo I', 1, SEM1, 5, 0, 5, False, False, False, [], ''),
    ('8319', 'Física I (Mecánica)', 1, SEM1, 4, 2, 5, False, False, True, [], ''),
    ('1547', 'Química I', 1, SEM1, 3, 3, 4, False, False, True, [], ''),
    ('8355', 'Inglés I', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('1548', 'Dibujo I', 1, SEM1, 2, 4, 4, False, False, False, [], ''),
    ('0741', 'Desarrollo Lógico y Algorítmos', 1, SEM1, 3, 2, 4, False, False, False, [], ''),
    ('8360', 'Comunicación Oral y Escrita', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('1403', 'Geografía de Panamá', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('7988', 'Cálculo II', 1, SEM1, 5, 0, 5, False, False, False, ['7987'], ''),
    ('8322', 'Cálculo III', 1, SEM1, 4, 0, 4, False, False, False, ['7987'], ''),
    ('8320', 'Física II (Electricidad y Magnetismo)', 1, SEM1, 4, 2, 5, False, False, True, ['8319'], ''),
    ('8403', 'Ingles II', 1, SEM1, 3, 0, 3, False, False, False, ['8355'], ''),

    ('0709', 'Ecuaciones Diferenciales Ordinarias', 2, SEM1, 5, 0, 5, False, False, False, ['7988'], ''),
    ('2380', 'Estadística', 2, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('1185', 'Estática', 2, SEM1, 3, 0, 3, False, False, False, ['8322'], ''),
    ('1186', 'Tecnología Mecánica', 2, SEM1, 0, 3, 1, False, False, True, [], ''),
    ('1407', 'Historia de Panamá', 2, SEM1, 3, 0, 3, False, False, False, [], ''),

    ('8321', 'Matemática Superiores para Ing.', 2, SEM2, 5, 0, 5, False, False, False, ['0709'], ''),
    ('0590', 'Circuitos I', 2, SEM2, 5, 2, 6, True, False, True, ['8320'], ''),
    ('0864', 'Teoría Electromagnética I', 2, SEM2, 4, 0, 4, False, False, False, ['8320'], ''),
    ('8442', 'Métodos Numéricos', 2, SEM2, 3, 2, 4, False, False, True, ['0709'], ''),
    ('1187', 'Dinámica', 2, SEM2, 3, 0, 3, False, False, False, ['1185'], ''),
    ('7896', 'Mecanica de Materiales', 2, SEM2, 4, 2, 5, False, False, True, ['1185'], ''),
    ('1752a', 'Electiva Complementaria', 2, SEM2, 3, 0, 3, False, True, False, [], ''),

    ('0614', 'Termodinámica I', 3, SEM1, 3, 0, 3, True, False, False, ['8321'], ''),
    ('1188', 'Circuitos II', 3, SEM1, 5, 0, 5, False, False, False, ['0590'], ''),
    ('3608', 'Circuitos III', 3, SEM1, 3, 2, 4, False, False, True, ['0590'], ''),
    ('7128', 'Mecanica de Fluidos I', 3, SEM1, 3, 2, 4, False, False, True, ['1187'], ''),
    ('0867', 'Teoría Electromagnética II', 3, SEM1, 4, 0, 4, True, False, False, ['0864'], ''),
    ('0869', 'Fundamentos de Electrónica', 3, SEM1, 4, 3, 5, True, False, True, ['0590'], ''),

    ('0615', 'Termodinámica II', 3, SEM2, 3, 0, 3, True, False, False, ['0614'], ''),
    ('3943', 'Mecanica de Fluidos II', 3, SEM2, 3, 2, 4, True, False, True, ['7128'], ''),
    ('0874', 'Conversión de Energía I', 3, SEM2, 3, 3, 4, True, False, True, ['3608'], ''),
    ('0873', 'Tecnología Eléctrica', 3, SEM2, 0, 3, 1, False, False, True, ['0864'], ''),
    ('0894', 'Circuitos Lógicos Electrónicos', 3, SEM2, 3, 3, 4, True, False, True, ['0869'], ''),
    ('3505', 'Diseno Mecanico I', 3, SEM2, 3, 0, 3, False, False, False, ['7896'], ''),
    ('1752b', 'Electiva Complementaria', 3, SEM2, 3, 0, 3, False, True, False, [], ''),

    ('1122', 'Conversión de Energía II', 4, SEM1, 3, 3, 4, True, False, True, ['0874'], ''),
    ('1192', 'Teoría de Control I', 4, SEM1, 4, 2, 5, True, False, True, ['8321'], ''),
    ('7451', 'Transferencia de Calor', 4, SEM1, 3, 2, 4, True, False, True, ['0615'], ''),
    ('3940', 'Dinamica Aplicada', 4, SEM1, 3, 2, 4, True, False, True, ['8321'], ''),
    ('3605', 'Diseno Mecanico II', 4, SEM1, 3, 0, 3, True, False, False, ['3505'], ''),
    ('7897', 'Ciencia de los Materiales I', 4, SEM1, 3, 3, 4, True, False, True, ['1547'], ''),

    ('3067', 'Ética Profesional', 4, SEM2, 2, 0, 2, False, False, False, [], ''),
    ('2392', 'Sistemas de Potencia', 4, SEM2, 5, 2, 6, True, False, True, ['3608'], ''),
    ('1193', 'Teoría de Control II', 4, SEM2, 4, 3, 5, True, False, True, ['1192'], ''),
    ('7900', 'Ciencias de los Materiales II', 4, SEM2, 3, 3, 4, True, False, True, ['7897'], ''),
    ('1752c', 'Electiva Complementaria', 4, SEM2, 3, 0, 3, False, True, False, [], ''),

    ('0878', 'Diseño Eléctrico e Iluminación', 5, SEM1, 4, 0, 4, True, False, False, ['2392'], ''),
    ('1549', 'Ambiente y Sostenibilidad', 5, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('3952', 'Turbomaquinaria', 5, SEM1, 3, 2, 4, True, False, True, ['0615', '3943'], ''),
    ('1123', 'Electrónica de Potencia', 5, SEM1, 3, 3, 4, True, False, True, ['0869'], ''),
    ('1128', 'Líneas y Subestaciones', 5, SEM1, 4, 0, 4, True, False, False, ['2392'], ''),
    ('1178c', 'Asignaturas Electivas', 5, SEM1, 0, 0, 4, True, True, False, [], ''),
    ('4985', 'Trabajo de Graduacion I', 5, SEM1, 1, 4, 3, True, False, False, [], ''),

    ('1173', 'Control de Sist. Secuenciales y Comb.', 5, SEM2, 3, 3, 4, True, False, True, ['0894'], ''),
    ('7906', 'Diseño de Sistemas Termicos y Fluidicos', 5, SEM2, 3, 2, 4, True, False, True, ['7451'], ''),
    ('4368', 'Aire Acondicionado y Refrig.', 5, SEM2, 3, 2, 4, True, False, True, ['7451'], ''),
    ('7908', 'Plantas de Potencia', 5, SEM2, 3, 2, 4, True, False, False, ['7451'], ''),
    ('0880', 'Proyecto de Ingeniería', 5, SEM2, 3, 3, 4, False, False, True, [], ''),
    ('1178d', 'Asignaturas Electivas', 5, SEM2, 0, 0, 4, True, True, False, [], ''),
    ('1752d', 'Electiva Complementaria', 5, SEM2, 3, 0, 3, False, True, False, [], ''),
    ('8501', 'Trabajo de Graduacion II', 5, SEM2, 1, 4, 3, True, False, False, [], ''),
]
# NOTA DE INTEGRIDAD: el plan de Ing. Electromecánica declara 243 créditos
# totales. Con las 62 asignaturas transcritas aquí (incluidas las 4 casillas
# reales de "Electiva Complementaria" y las 2 de "Asignaturas Electivas")
# se llega a 240. Los 3 créditos restantes corresponden al ítem Nº 18 de la
# tabla oficial, cuya fila se perdió en la extracción del PDF (la numeración
# salta de 17 a 19): no se transcribe aquí para no inventar datos; revisar
# la página del plan de estudio de Ing. Electromecánica en el PDF original
# para completar ese único curso faltante.

# ---------------------------------------------------------------------------
# FII - Licenciatura en Ingeniería Logística y Cadena de Suministro
# ---------------------------------------------------------------------------
ASIGNATURAS_LILCS = [
    ('7987', 'Cálculo I', 1, SEM1, 5, 0, 5, False, False, False, [], ''),
    ('8319', 'Física I (Mecánica)', 1, SEM1, 4, 2, 5, False, False, True, [], ''),
    ('1547', 'Química I', 1, SEM1, 3, 3, 4, False, False, True, [], ''),
    ('8355', 'Inglés I', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('1548', 'Dibujo I', 1, SEM1, 2, 4, 4, False, False, False, [], ''),
    ('0741', 'Desarrollo Lógico y Algorítmos', 1, SEM1, 3, 2, 4, False, False, False, [], ''),
    ('8360', 'Comunicación Oral y Escrita', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('1403', 'Geografía de Panamá', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('7988', 'Cálculo II', 1, SEM1, 5, 0, 5, False, False, False, ['7987'], ''),
    ('8322', 'Cálculo III', 1, SEM1, 4, 0, 4, False, False, False, ['7987'], ''),
    ('8320', 'Física II (Electricidad y Magnetismo)', 1, SEM1, 4, 2, 5, False, False, True, ['8319'], ''),
    ('8403', 'Ingles II', 1, SEM1, 3, 0, 3, False, False, False, ['8355'], ''),

    ('8443', 'Estadística I', 2, SEM1, 4, 0, 4, True, False, False, ['7988'], ''),
    ('0709', 'Ecuaciones Diferenciales Ordinarias', 2, SEM1, 5, 0, 5, False, False, False, ['7988'], ''),
    ('8030', 'Sistemas Contables', 2, SEM1, 3, 0, 3, False, False, False, [], 'Cursar segundo año'),
    ('3060', 'Seguridad e Higiene Ocupacional', 2, SEM1, 3, 0, 3, True, False, False, [], 'Cursar segundo año'),
    ('3020', 'Administración', 2, SEM1, 3, 0, 3, False, False, False, [], 'Cursar segundo año'),
    ('7982', 'Principios de Economía', 2, SEM1, 3, 0, 3, False, False, False, [], 'Cursar segundo año'),
    ('0998', 'Introducción a la Cadena de Suministro', 2, SEM1, 3, 0, 3, False, False, False, [], 'Cursar segundo año'),
    ('1407', 'Historia de Panamá', 2, SEM1, 3, 0, 3, False, False, False, [], 'Cursar segundo año'),

    ('8444', 'Estadística II', 2, SEM2, 4, 0, 4, True, False, False, ['8443'], ''),
    ('0542', 'Mecánica', 2, SEM2, 4, 0, 4, False, False, False, ['8320'], ''),
    ('8530', 'Ciencia de los Materiales I', 2, SEM2, 2, 3, 3, False, False, True, ['1547'], ''),
    ('3957', 'Contabilidad de Costos', 2, SEM2, 3, 0, 3, True, False, False, ['8030'], ''),
    ('8321', 'Matemática Superiores para Ing.', 2, SEM2, 5, 0, 5, False, False, False, ['0709'], ''),
    ('0769', 'Gestión de la Calidad y Serv. al Cliente', 2, SEM2, 4, 0, 4, True, False, False, ['3020'], ''),
    ('3053', 'Comportamiento Organizacional', 2, SEM2, 3, 0, 3, False, False, False, ['3020'], ''),

    ('1088', 'Envase, Embalaje y Manejo de Materiales', 3, SEM1, 3, 2, 4, False, False, False, ['8530'], ''),
    ('1089', 'Administración de Compras y Suministro', 3, SEM1, 3, 0, 3, True, False, False, [], 'Cursar tercer año'),
    ('1000', 'Transporte I', 3, SEM1, 3, 0, 3, True, False, False, ['0998'], ''),
    ('8543', 'Ingenieria Economica', 3, SEM1, 4, 0, 4, False, False, False, ['3957'], ''),
    ('1090', 'Fundamentos de Termodinámica', 3, SEM1, 3, 2, 4, False, False, False, [], 'Cursar tercer año'),
    ('8542', 'Administración de Recursos Humanos', 3, SEM1, 4, 0, 4, False, False, False, ['3053'], ''),
    ('1549', 'Ambiente y Sostenibilidad', 3, SEM1, 3, 0, 3, False, False, False, [], ''),

    ('1091', 'Manejo de Mercancía en Atmósferas Contr.', 3, SEM2, 3, 2, 4, False, False, False, ['1088', '1090'], ''),
    ('1094', 'Negocios y Logística Internacional', 3, SEM2, 3, 0, 3, False, False, False, [], 'Cursar tercer año'),
    ('8536', 'Administracion Financiera', 3, SEM2, 4, 0, 4, False, False, False, ['8543'], ''),
    ('0983', 'Fundamentos de Mercadotecnia', 3, SEM2, 4, 0, 4, False, False, False, ['3020'], 'Cursar tercer año'),
    ('7223', 'Investigacion de Operaciones I', 3, SEM2, 4, 0, 4, True, False, False, ['0709'], ''),
    ('3057', 'Estudio de Trabajo', 3, SEM2, 4, 2, 5, True, False, False, ['3060'], ''),

    ('1092', 'Administración de Inventarios', 4, SEM1, 3, 0, 3, True, False, False, ['1089'], ''),
    ('0777', 'Planificacion y Gestion de las Oper.', 4, SEM1, 4, 0, 4, True, False, False, [], 'Cursar cuarto año'),
    ('1093', 'Análisis y Dis. de Proc. de la Cad. Sum.', 4, SEM1, 3, 0, 3, True, False, False, ['3057'], ''),
    ('3055', 'Formación de Emprendedores', 4, SEM1, 3, 0, 3, True, False, False, ['3020', '8030'], ''),
    ('0241', 'Metodología de la Investigación', 4, SEM1, 4, 0, 4, False, False, False, [], ''),
    ('7230', 'Investigacion de Operaciones II', 4, SEM1, 4, 0, 4, False, False, False, ['7223'], ''),
    ('1087', 'Transporte II', 4, SEM1, 3, 0, 3, True, False, False, ['1000', '8444'], ''),

    ('1098', 'Normativa y Procesos Aduaneros', 4, SEM2, 3, 0, 3, False, False, False, ['1093'], ''),
    ('0780', 'Almacenes y Centros de Distribución', 4, SEM2, 3, 0, 3, False, False, False, ['1092'], ''),
    ('1099', 'Sistemas de Inf. Aplicados a Logística', 4, SEM2, 4, 2, 5, False, False, True, [], 'Cursar cuarto año'),
    ('1100', 'Lean Supply Chain Management', 4, SEM2, 3, 0, 3, False, False, False, ['0769'], ''),
    ('1101', 'Trabajo de Graduación I', 4, SEM2, 3, 0, 3, False, False, False, [], 'Cursar cuarto año'),
    ('0548', 'Formulación y Evaluación de Proyectos', 4, SEM2, 4, 0, 4, False, False, False, ['8536'], ''),
    ('3063', 'Legislación Laboral y Comercial', 4, SEM2, 3, 0, 3, False, False, False, [], 'Cursar cuarto año'),

    ('1180', 'Introducción a la Vida Laboral', 4, VER, 1, 0, 1, False, False, False, [], 'Haber aprobado 4to año completo'),

    ('1102', 'Gestión del Riesgo de la Cadena de Sum.', 5, SEM1, 3, 0, 3, False, False, False, ['0548', '1093'], ''),
    ('1103', 'Simulación Aplicada a la Cadena de Sum.', 5, SEM1, 3, 2, 4, False, False, True, [], 'Cursar el quinto año'),
    ('1105', 'Trabajo de Graduación II', 5, SEM1, 3, 0, 3, False, False, False, [], 'Cursar el quinto año'),
    ('0676', 'Materia Electiva', 5, SEM1, 3, 0, 3, False, True, False, ['0780'], ''),
    ('3067', 'Ética Profesional', 5, SEM1, 2, 0, 2, False, False, False, ['3063'], 'Cursar el quinto año'),
    ('3068', 'Gerencia Estrategica', 5, SEM1, 3, 0, 3, False, False, False, ['0548'], ''),
    ('0719', 'Gestión de la Producción mas Limpia', 5, SEM1, 3, 0, 3, False, False, False, [], ''),
]

# ---------------------------------------------------------------------------
# FII - Licenciatura en Ingenieria Mecanica Industrial
# ---------------------------------------------------------------------------
ASIGNATURAS_LIMI = [
    ('7987', 'Cálculo I', 1, SEM1, 5, 0, 5, False, False, False, [], ''),
    ('8319', 'Física I (Mecánica)', 1, SEM1, 4, 2, 5, False, False, True, [], ''),
    ('1547', 'Química I', 1, SEM1, 3, 3, 4, False, False, True, [], ''),
    ('8355', 'Inglés I', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('1548', 'Dibujo I', 1, SEM1, 2, 4, 4, False, False, False, [], ''),
    ('0741', 'Desarrollo Lógico y Algorítmos', 1, SEM1, 3, 2, 4, False, False, False, [], ''),
    ('8360', 'Comunicación Oral y Escrita', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('1403', 'Geografía de Panamá', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('7988', 'Cálculo II', 1, SEM1, 5, 0, 5, False, False, False, ['7987'], ''),
    ('8322', 'Cálculo III', 1, SEM1, 4, 0, 4, False, False, False, ['7987'], ''),
    ('8320', 'Física II (Electricidad y Magnetismo)', 1, SEM1, 4, 2, 5, False, False, True, ['8319'], ''),
    ('8403', 'Ingles II', 1, SEM1, 3, 0, 3, False, False, False, ['8355'], ''),

    ('3020', 'Administración', 2, SEM1, 3, 0, 3, False, False, False, [], 'Cursar segundo año'),
    ('0709', 'Ecuaciones Diferenciales Ordinarias', 2, SEM1, 5, 0, 5, False, False, False, ['7988'], ''),
    ('8442', 'Métodos Numéricos', 2, SEM1, 3, 2, 4, False, False, True, ['0741', '8322'], ''),
    ('8001', 'Estatica', 2, SEM1, 4, 0, 4, False, False, False, ['7988'], ''),
    ('3024', 'Sistemas Electricos', 2, SEM1, 3, 2, 4, False, False, True, ['8320'], ''),
    ('0239', 'Contabilidad y Control de Costos', 2, SEM1, 2, 2, 3, False, False, False, [], 'Cursar segundo año'),

    ('0623', 'Tecnología Mecánica', 2, SEM2, 3, 3, 4, True, False, True, ['1548'], ''),
    ('8321', 'Matemática Superiores para Ing.', 2, SEM2, 5, 0, 5, False, False, False, ['0709'], ''),
    ('7896', 'Mecanica de Materiales', 2, SEM2, 4, 2, 5, False, False, True, ['0709', '8001'], ''),
    ('1550', 'Gestión del Talento Humano', 2, SEM2, 4, 0, 4, False, False, False, ['3020'], ''),
    ('8007', 'Dinamica', 2, SEM2, 4, 0, 4, False, False, False, ['8001'], ''),
    ('8532', 'Economia Aplicada', 2, SEM2, 4, 0, 4, False, False, False, ['3020', '7987'], ''),

    ('1407', 'Historia de Panamá', 2, VER, 3, 0, 3, True, False, False, [], ''),
    ('1549', 'Ambiente y Sostenibilidad', 2, VER, 3, 0, 3, True, False, False, [], ''),

    ('8443', 'Estadística I', 3, SEM1, 4, 0, 4, True, False, False, ['7988'], ''),
    ('7128', 'Mecanica de Fluidos I', 3, SEM1, 3, 2, 4, False, False, True, ['8007', '8321'], ''),
    ('7123', 'Termodinamica I', 3, SEM1, 4, 1, 4, False, False, True, ['8320', '8321'], ''),
    ('7125', 'Diseno de Elem. de Maquinas I', 3, SEM1, 4, 0, 4, False, False, False, ['0623', '7896'], ''),
    ('7897', 'Ciencia de los Materiales I', 3, SEM1, 3, 3, 4, False, False, True, ['1547', '7896'], ''),
    ('7215', 'Dinamica Aplicada y Teoria de Control', 3, SEM1, 3, 2, 4, False, False, True, ['8007', '8321'], ''),

    ('8444', 'Estadística II', 3, SEM2, 4, 0, 4, True, False, False, ['8443'], ''),
    ('7134', 'Diseno de Elem. de Maquinas II', 3, SEM2, 4, 0, 4, False, False, False, ['7125'], ''),
    ('7900', 'Ciencias de los Materiales II', 3, SEM2, 3, 3, 4, False, False, True, ['7897'], ''),
    ('3943', 'Mecanica de Fluidos II', 3, SEM2, 3, 2, 4, True, False, True, ['7128'], ''),
    ('7139', 'Termodinamica II', 3, SEM2, 3, 2, 4, False, False, False, ['7123'], ''),
    ('3060', 'Seguridad e Higiene Ocupacional', 3, SEM2, 3, 0, 3, True, False, False, [], ''),

    ('3961', 'Instrumentacion y Control', 4, SEM1, 3, 2, 4, False, False, True, ['7215', '8320'], ''),
    ('3057', 'Estudio de Trabajo', 4, SEM1, 4, 2, 5, True, False, False, ['3060'], ''),
    ('7223', 'Investigacion de Operaciones I', 4, SEM1, 4, 0, 4, True, False, False, ['8321'], ''),
    ('0400', 'Gestión y Control de Calidad', 4, SEM1, 3, 2, 4, True, False, False, ['8444'], ''),
    ('8531', 'Ingenieria Economica', 4, SEM1, 4, 0, 4, True, False, False, ['0239'], ''),
    ('0241', 'Metodología de la Investigación', 4, SEM1, 4, 0, 4, False, False, False, ['8444'], ''),

    ('8533', 'Mantenimiento Industrial', 4, SEM2, 3, 0, 3, False, False, False, ['3020'], ''),
    ('1551', 'Mercadeo', 4, SEM2, 2, 2, 3, True, False, False, ['8444'], ''),
    ('3055', 'Formación de Emprendedores', 4, SEM2, 3, 0, 3, True, False, False, ['0239', '3020'], ''),
    ('8870', 'Turbomaquinas', 4, SEM2, 3, 2, 4, True, False, True, ['3943'], ''),
    ('7230', 'Investigacion de Operaciones II', 4, SEM2, 4, 0, 4, False, False, False, ['7223'], ''),
    ('7451', 'Transferencia de Calor', 4, SEM2, 3, 2, 4, True, False, True, ['7139'], ''),

    ('0482', 'Práctica en Empresas', 4, VER, 0, 2, 1, False, False, False, [], 'Cursar cuarto año'),

    ('7906', 'Diseño de Sistemas Termicos y Fluidicos', 5, SEM1, 3, 2, 4, False, False, True, ['7451'], ''),
    ('3063', 'Legislación Laboral y Comercial', 5, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('8536', 'Administracion Financiera', 5, SEM1, 4, 0, 4, True, False, False, ['8531'], ''),
    ('0490', 'Materia Electiva', 5, SEM1, 3, 0, 3, False, True, False, [], ''),
    ('8538', 'Instalaciones Electricas Ind.', 5, SEM1, 3, 2, 4, False, False, True, ['3024'], ''),
    ('3069', 'Planificacion', 5, SEM1, 5, 0, 5, False, False, False, ['7230'], ''),
    ('7653', 'Trabajo de Graduacion 1', 5, SEM1, 3, 0, 3, False, False, False, [], ''),

    ('3067', 'Ética Profesional', 5, SEM2, 2, 0, 2, False, False, False, [], ''),
    ('8539', 'Aire Acondicionado y Refrigeracion', 5, SEM2, 3, 2, 4, True, False, True, ['3943'], ''),
    ('1552', 'Simulación de Eventos Discretos', 5, SEM2, 2, 2, 3, True, False, True, ['8444'], ''),
    ('7908', 'Plantas de Potencia', 5, SEM2, 3, 2, 4, True, False, False, ['7139'], ''),
    ('0497', 'Formulación, Eval. y Gestión de Proy.', 5, SEM2, 4, 0, 4, True, False, False, ['1551', '8536'], ''),
    ('7907', 'Procesos y Equipo de Combustión', 5, SEM2, 3, 2, 4, True, False, True, ['7139'], ''),
    ('7654', 'Trabajo de Graduacion II', 5, SEM2, 3, 0, 3, False, False, False, [], 'Haber matriculado Trabajo de Graduación I'),
]

# ---------------------------------------------------------------------------
# FIM - Licenciatura en Ingeniería Aeronáutica M-2025
# ---------------------------------------------------------------------------
ASIGNATURAS_LIA = [
    ('7987', 'Cálculo I', 1, SEM1, 5, 0, 5, False, False, False, [], ''),
    ('8319', 'Física I (Mecánica)', 1, SEM1, 4, 2, 5, False, False, True, [], ''),
    ('1547', 'Química I', 1, SEM1, 3, 3, 4, False, False, True, [], ''),
    ('8355', 'Inglés I', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('0741', 'Desarrollo Lógico y Algorítmos', 1, SEM1, 3, 2, 4, False, False, False, [], ''),
    ('8360', 'Comunicación Oral y Escrita', 1, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('7988', 'Cálculo II', 1, SEM1, 5, 0, 5, False, False, False, ['7987'], ''),
    ('8322', 'Cálculo III', 1, SEM1, 4, 0, 4, False, False, False, ['7987'], ''),
    ('8320', 'Física II (Electricidad y Magnetismo)', 1, SEM1, 4, 2, 5, False, False, True, ['8319'], ''),
    ('8403', 'Ingles II', 1, SEM1, 3, 0, 3, False, False, False, ['8355'], ''),
    ('1548', 'Dibujo I', 1, SEM1, 2, 4, 4, False, False, False, [], ''),
    ('1403', 'Geografía de Panamá', 1, SEM1, 3, 0, 3, False, False, False, [], ''),

    ('0709', 'Ecuaciones Diferenciales Ordinarias', 2, SEM1, 5, 0, 5, False, False, False, ['7988'], ''),
    ('8001', 'Estática', 2, SEM1, 4, 0, 4, False, False, False, ['7988', '8319'], ''),
    ('7894', 'Programacion', 2, SEM1, 3, 2, 4, False, False, True, ['0741'], ''),
    ('1407', 'Historia de Panamá', 2, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('8005', 'Probabilidad y Estadistica', 2, SEM1, 3, 0, 3, False, False, False, ['7988'], ''),
    ('8867', 'Diseño y Creatividad I', 2, SEM1, 2, 2, 3, False, False, False, [], ''),

    ('8321', 'Matemática Superiores para Ing.', 2, SEM2, 5, 0, 5, False, False, False, ['0709', '8322'], ''),
    ('1553', 'Métodos Numéricos', 2, SEM2, 3, 3, 4, False, False, True, ['0709', '7894'], ''),
    ('8007', 'Dinámica', 2, SEM2, 4, 0, 4, False, False, False, ['8001'], ''),
    ('7896', 'Mecanica de Materiales', 2, SEM2, 4, 2, 5, False, False, True, ['8001'], ''),
    ('0623', 'Tecnología Mecánica', 2, SEM2, 3, 3, 4, True, False, True, ['1548'], ''),
    ('1767', 'Introduc. a la Ingeniería Aeroespacial', 2, SEM2, 2, 0, 2, False, False, False, [], ''),

    ('7125', 'Diseno de Elem. de Maquinas I', 3, SEM1, 4, 0, 4, False, False, False, ['0623', '7896'], ''),
    ('7123', 'Termodinamica I', 3, SEM1, 4, 1, 4, False, False, True, ['1547', '8321'], ''),
    ('1768', 'Fundam. de Sistemas Dinámicos Aeroespac.', 3, SEM1, 4, 0, 4, True, False, False, ['1553', '8007'], ''),
    ('7128', 'Mecanica de Fluidos I', 3, SEM1, 3, 2, 4, False, False, True, ['8007', '8321'], ''),
    ('7897', 'Ciencia de los Materiales I', 3, SEM1, 3, 3, 4, False, False, True, ['1547', '7896'], ''),
    ('3940', 'Dinamica Aplicada', 3, SEM1, 3, 2, 4, True, False, True, ['8007', '8321'], ''),

    ('7134', 'Diseno de Elem. de Maquinas II', 3, SEM2, 4, 0, 4, False, False, False, ['7125'], ''),
    ('7139', 'Termodinamica II', 3, SEM2, 3, 2, 4, True, False, False, ['7123'], ''),
    ('8869', 'Ingenieria Electrica', 3, SEM2, 3, 2, 4, False, False, True, ['8320'], ''),
    ('1769', 'Dinámica de Gases', 3, SEM2, 3, 2, 4, True, False, True, ['7128'], ''),
    ('7900', 'Ciencias de los Materiales II', 3, SEM2, 3, 3, 4, True, False, True, ['7897'], ''),
    ('7585', 'Teoria de Control', 3, SEM2, 3, 2, 4, False, False, True, ['3940', '8321'], ''),

    ('0422', 'Seguridad en Aviación', 3, VER, 3, 0, 3, False, False, False, [], 'Cursar tercer año'),
    ('0423', 'Regulaciones Aeronáuticas', 3, VER, 3, 0, 3, False, False, False, [], 'Cursar tercer año'),

    ('1770', 'Aerodinámica', 4, SEM1, 3, 2, 4, True, False, True, ['1769'], ''),
    ('1771', 'Sist. Neumáticos e Hidráulicos de Aeron.', 4, SEM1, 2, 3, 3, False, False, True, ['7128'], ''),
    ('7902', 'Ingeniería de Manufactura', 4, SEM1, 3, 3, 4, False, False, True, ['7900'], ''),
    ('7451', 'Transferencia de Calor', 4, SEM1, 3, 2, 4, True, False, True, ['7139'], ''),
    ('7898', 'Electronica Industrial', 4, SEM1, 3, 3, 4, False, False, True, ['8869'], ''),
    ('1549', 'Ambiente y Sostenibilidad', 4, SEM1, 3, 0, 3, False, False, False, [], ''),

    ('1772', 'Mecánica de Vuelo', 4, SEM2, 3, 0, 3, False, False, False, ['1770'], ''),
    ('1773', 'Motores de Aeronaves I', 4, SEM2, 4, 0, 4, True, False, False, ['1769', '7451'], ''),
    ('0421', 'Materiales Compuestos', 4, SEM2, 3, 0, 3, False, False, False, ['7897'], ''),
    ('0428', 'Sistemas de Aeronaves I', 4, SEM2, 3, 0, 3, False, False, False, [], ''),
    ('1774', 'Sist. de Acondic. de Aire en Aeronaves', 4, SEM2, 3, 0, 3, False, False, False, ['7451'], ''),
    ('0425', 'Mecánica de Estructuras de Aeronaves', 4, SEM2, 4, 0, 4, True, False, False, ['7896'], ''),
    ('7699', 'Admón. y Eval. de Proy.', 4, SEM2, 3, 0, 3, False, False, False, [], ''),

    ('1775', 'Dinám. y Control de Vehículos Aeroespac.', 5, SEM1, 3, 0, 3, True, False, False, ['1768', '7585'], ''),
    ('0433', 'Sistemas de Aeronaves II', 5, SEM1, 3, 0, 3, False, False, False, [], ''),
    ('1776', 'Sistemas de Navegación y Comunicación', 5, SEM1, 3, 2, 4, False, False, True, ['7898'], ''),
    ('1777', 'Sistemas Eléctricos de las Aeronaves', 5, SEM1, 3, 2, 4, False, False, True, ['7898'], ''),
    ('1778', 'Motores de Aeronaves II', 5, SEM1, 4, 0, 4, False, False, False, ['1773'], ''),
    ('1779', 'Materia Electiva', 5, SEM1, 3, 0, 3, False, True, False, [], ''),
    ('0429', 'Trabajo de Graduación I', 5, SEM1, 1, 4, 3, True, False, False, [], ''),

    ('1780', 'Reparación de Estructuras de Aeronaves', 5, SEM2, 2, 4, 4, False, False, True, ['0425'], ''),
    ('1781', 'Mantenimiento de Motores de Aeronaves', 5, SEM2, 2, 3, 3, False, False, True, ['1778'], ''),
    ('1782', 'Comp. y Sistemas Electrónicos de Aerona.', 5, SEM2, 2, 3, 3, False, False, True, ['1777'], ''),
    ('1783', 'Métodos de Inspección de Aeronaves', 5, SEM2, 2, 3, 3, False, False, True, [], ''),
    ('1784', 'Proyecto de Ingeniería Aeronáutica', 5, SEM2, 2, 2, 3, True, False, False, ['0425', '1772'], ''),
    ('0436', 'Trabajo de Graduación II', 5, SEM2, 1, 4, 3, True, False, False, [], ''),
]

# ---------------------------------------------------------------------------
# FISC - Licenciatura en Ciberseguridad
# ---------------------------------------------------------------------------
ASIGNATURAS_LCS = [
    ('1256', 'Intrducción a la Ciberseguridad', 1, SEM1, 2, 3, 3, False, False, True, [], ''),
    ('0741', 'Desarrollo Lógico y Algorítmos', 1, SEM1, 3, 2, 4, False, False, False, [], ''),
    ('8054', 'Matemática I', 1, SEM1, 5, 0, 5, False, False, False, [], ''),
    ('1257', 'Gestión de Sistemas Operativos I', 1, SEM1, 1, 4, 3, False, False, True, [], ''),
    ('0859', 'Ingles Técnico I', 1, SEM1, 3, 0, 3, False, False, False, [], ''),

    ('8059', 'Matemática II', 1, SEM2, 5, 0, 5, False, False, False, ['8054'], ''),
    ('1258', 'Programación I', 1, SEM2, 2, 3, 3, False, False, True, ['0741'], ''),
    ('8361', 'Sistemas Colaborativos', 1, SEM2, 3, 1, 3, False, False, True, [], ''),
    ('1259', 'Gestión de Sistemas Operatvos II', 1, SEM2, 1, 4, 3, False, False, True, ['1257'], ''),
    ('1260', 'Redes de Computadoras I', 1, SEM2, 2, 3, 3, False, False, True, ['1257'], ''),
    ('1261', 'Estructura de Datos', 1, SEM2, 3, 1, 3, False, False, False, ['0741'], ''),

    ('1262', 'Redacción de Infor. Téc y Expresión Oral', 1, VER, 3, 0, 3, False, False, False, [], ''),
    ('0752', 'Inglés Técnico II', 1, VER, 2, 2, 3, False, False, True, ['0859'], ''),
    ('1263', 'Geografía de Panamá', 1, VER, 3, 0, 3, False, False, False, [], ''),

    ('1264', 'Organización del Computador', 2, SEM1, 2, 3, 3, True, False, True, ['1259'], ''),
    ('1265', 'Programación II', 2, SEM1, 2, 3, 3, False, False, True, ['1258'], ''),
    ('1266', 'Redes de Computdoras II', 2, SEM1, 2, 3, 3, True, False, True, ['1260'], ''),
    ('8066', 'Matemáticas III', 2, SEM1, 5, 0, 5, False, False, False, ['8059'], ''),
    ('1267', 'Ciberseguridad I', 2, SEM1, 1, 4, 3, True, False, True, ['1256'], ''),
    ('1268', 'Base de Datos Seguras', 2, SEM1, 2, 3, 3, False, False, True, ['1261'], ''),

    ('1269', 'Desarrollo Web', 2, SEM2, 2, 3, 3, False, False, True, ['1265'], ''),
    ('1270', 'Criptografía', 2, SEM2, 2, 3, 3, True, False, True, ['8066'], ''),
    ('1271', 'Estadística y Probabilidades', 2, SEM2, 3, 2, 4, False, False, True, [], ''),
    ('1272', 'Sistemas Embebidos', 2, SEM2, 1, 4, 3, True, False, True, ['1264'], ''),
    ('1296', 'Ciberseguridad II', 2, SEM2, 1, 4, 3, True, False, True, ['1267'], ''),

    ('8011', 'Ecología General', 2, VER, 3, 0, 3, False, False, False, [], ''),
    ('1274', 'Historia de Panamá', 2, VER, 3, 0, 3, False, False, False, [], ''),
    ('1275', 'Metodología de la Investigación', 2, VER, 2, 2, 3, False, False, False, ['1271'], ''),

    ('1276', 'Inteligen. Artificial Apli. a la Cibers.', 3, SEM1, 2, 3, 3, True, False, True, ['1271'], ''),
    ('1277', 'Contabilidad General', 3, SEM1, 3, 1, 3, False, False, False, [], ''),
    ('1278', 'Ciberseguridad III', 3, SEM1, 1, 4, 3, True, False, True, ['1296'], ''),
    ('1279', 'Ciberderecho: Priv., Ética y Der. Digit.', 3, SEM1, 3, 0, 3, False, False, False, [], 'Cursar el último año'),
    ('1280', 'Ciberseguridad IV', 3, SEM1, 1, 4, 3, True, False, True, ['1272'], ''),
    ('1281', 'Gestión de Almacenamiento de Informa.', 3, SEM1, 1, 4, 3, False, False, True, [], 'Cursar el último año'),

    ('1282', 'Ciberseguridad V', 3, SEM2, 1, 4, 3, True, False, True, ['1280'], ''),
    ('1283', 'Prueb. de Pen. y Eval. de la Seguridad', 3, SEM2, 1, 4, 3, True, False, True, ['1280'], ''),
    ('1284', 'Gestión de Incidentes y Anál. de Riesgo', 3, SEM2, 3, 2, 4, True, False, True, ['1278', '1280'], ''),
    ('1285', 'Topicos Especiales I', 3, SEM2, 2, 2, 3, False, False, True, [], 'Cursar el último año'),
    ('1286', 'Ciberinformática', 3, SEM2, 2, 3, 3, True, False, True, ['1270'], ''),

    ('1287', 'Práctica Profesional en Ciberseguridad', 3, VER, 4, 4, 5, False, False, False, [], 'Haber aprobado II sem. de III año'),

    ('1288', 'Sistema de Gestión de la Ciberseguridad', 4, SEM1, 3, 2, 4, True, False, True, [], 'Haber cumplido el programa intermedio de técnico'),
    ('1289', 'Admon. y Seguridad de Entor. en la Nube', 4, SEM1, 1, 4, 3, True, False, True, [], 'Haber cumplido el programa intermedio de técnico'),
    ('1290', 'Topicos Especiales II', 4, SEM1, 2, 2, 3, False, False, True, [], 'Haber cumplido el programa intermedio de técnico'),
    ('1291', 'Análisis de Datos Cibernéticos', 4, SEM1, 1, 4, 3, True, False, True, [], 'Haber cumplido el programa intermedio de técnico'),
    ('8472', 'Formación de Emprendedores', 4, SEM1, 3, 0, 3, False, False, False, [], 'Haber cumplido el programa intermedio de técnico'),
    ('1292', 'Trabajo de Graduación I', 4, SEM1, 3, 0, 3, False, False, False, [], 'Haber cumplido el programa intermedio de técnico'),
    ('1295', 'Trabajo de Graduación II', 4, SEM1, 3, 0, 3, False, False, False, [], 'Haber cumplido el programa intermedio de técnico'),
]

CARRERAS_MALLAS = [
    ('LIQ', ASIGNATURAS_LIQ),
    ('LCEB', ASIGNATURAS_LCEB),
    ('LIC', ASIGNATURAS_LIC),
    ('LIMP', ASIGNATURAS_LIMP),
    ('LIE', ASIGNATURAS_LIE),
    ('LIEM', ASIGNATURAS_LIEM),
    ('LILCS', ASIGNATURAS_LILCS),
    ('LIMI', ASIGNATURAS_LIMI),
    ('LIA', ASIGNATURAS_LIA),
    ('LCS', ASIGNATURAS_LCS),
]


def seed_mallas(apps, schema_editor):
    Carrera = apps.get_model('academico', 'Carrera')
    Anio = apps.get_model('academico', 'Anio')
    Asignatura = apps.get_model('academico', 'Asignatura')

    anios_creados = {a.numero: a for a in Anio.objects.all()}

    for cod_carrera, asignaturas in CARRERAS_MALLAS:
        carrera = Carrera.objects.get(codigo=cod_carrera)

        # Primera pasada: crear todas las asignaturas de esta carrera (sin prerrequisitos)
        creadas = {}
        for (codigo, nombre, anio_num, periodo_tipo, h_clase, h_lab, creditos,
             fundamental, electiva, lab_pagado, prereqs, requisito_avance) in asignaturas:
            asignatura, _ = Asignatura.objects.get_or_create(
                carrera=carrera,
                codigo=codigo,
                defaults={
                    'nombre': nombre,
                    'anio': anios_creados[anio_num],
                    'creditos': creditos,
                    'horas_clase': h_clase,
                    'horas_laboratorio': h_lab,
                    'requiere_pago_laboratorio': lab_pagado,
                    'es_fundamental': fundamental,
                    'es_electiva': electiva,
                    'periodo_tipo': periodo_tipo,
                    'requisito_avance_texto': requisito_avance,
                }
            )
            creadas[codigo] = asignatura

        # Segunda pasada: conectar prerrequisitos reales (dentro de la misma carrera)
        for (codigo, *_resto, prereqs, _requisito) in asignaturas:
            if not prereqs:
                continue
            asignatura = creadas[codigo]
            for cod_prereq in prereqs:
                if cod_prereq in creadas:
                    asignatura.prerequisitos.add(creadas[cod_prereq])


def unseed_mallas(apps, schema_editor):
    Asignatura = apps.get_model('academico', 'Asignatura')
    Carrera = apps.get_model('academico', 'Carrera')

    for cod_carrera, asignaturas in CARRERAS_MALLAS:
        try:
            carrera = Carrera.objects.get(codigo=cod_carrera)
        except Carrera.DoesNotExist:
            continue
        codigos = [a[0] for a in asignaturas]
        Asignatura.objects.filter(carrera=carrera, codigo__in=codigos).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('academico', '0006_codigo_unico_por_carrera'),
    ]

    operations = [
        migrations.RunPython(seed_mallas, unseed_mallas),
    ]
