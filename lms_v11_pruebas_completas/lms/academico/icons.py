"""
Mapeo de asignaturas/cursos a íconos especializados (Font Awesome).

No requiere cambios en la base de datos: el ícono se calcula en tiempo real
a partir del nombre de la asignatura/curso, por lo que no introduce ninguna
columna derivada ni rompe la normalización a 3FN (no se almacena nada que
dependa de otro atributo no clave).
"""

# Cada entrada: (lista de palabras clave, clase de ícono FA, color hex)
_REGLAS = [
    (['programa', 'software', 'algorit', 'estructura de datos', 'python',
      'java', 'desarrollo web', 'desarrollo de aplicaciones'], 'fa-code', '#3b82f6'),
    (['base de datos', 'sql', 'datos'], 'fa-database', '#0891b2'),
    (['red', 'network', 'telecomunicacion'], 'fa-network-wired', '#6366f1'),
    (['matemat', 'algebra', 'calculo', 'geometr', 'estadistic', 'probabilidad'],
     'fa-square-root-alt', '#7c3aed'),
    (['fisica'], 'fa-atom', '#0ea5e9'),
    (['quimica'], 'fa-flask', '#059669'),
    (['biolog'], 'fa-dna', '#16a34a'),
    (['ingles', 'idioma', 'lenguaje', 'comunicacion', 'espanol', 'redaccion'],
     'fa-language', '#d97706'),
    (['contab', 'financ', 'costo', 'presupuesto'], 'fa-file-invoice-dollar', '#16a34a'),
    (['administra', 'gerencia', 'gestion', 'empresa', 'negocio'], 'fa-briefcase', '#d97706'),
    (['mercadeo', 'marketing', 'venta'], 'fa-bullhorn', '#f59e0b'),
    (['derecho', 'legal', 'legisla'], 'fa-balance-scale', '#334155'),
    (['electric', 'electron', 'circuito'], 'fa-bolt', '#eab308'),
    (['mecanic', 'termodinam', 'materiales'], 'fa-cogs', '#64748b'),
    (['civil', 'estructura', 'construccion', 'topograf'], 'fa-drafting-compass', '#92400e'),
    (['ambiental', 'ecolog', 'sostenib'], 'fa-leaf', '#22c55e'),
    (['salud', 'enfermer', 'medic', 'anatom', 'fisiolog'], 'fa-heartbeat', '#dc2626'),
    (['psicolog'], 'fa-brain', '#a855f7'),
    (['arte', 'diseno', 'grafic', 'dibujo'], 'fa-palette', '#ec4899'),
    (['musica'], 'fa-music', '#8b5cf6'),
    (['deporte', 'educacion fisica', 'recreac'], 'fa-running', '#f97316'),
    (['historia', 'social', 'humanidad', 'filosof', 'etica', 'civica'],
     'fa-landmark', '#78716c'),
    (['seguridad', 'ciberseguridad', 'auditoria'], 'fa-shield-alt', '#0f172a'),
    (['inteligencia artificial', 'machine learning', 'ia '], 'fa-robot', '#4338ca'),
    (['proyecto', 'metodolog', 'investigacion'], 'fa-tasks', '#0891b2'),
    (['practica', 'pasantia', 'seminario'], 'fa-user-tie', '#475569'),
]

ICONO_POR_DEFECTO = ('fa-book', '#1e40af')


def icono_asignatura(nombre):
    """Devuelve (clase_icono, color) según palabras clave en el nombre."""
    if not nombre:
        return ICONO_POR_DEFECTO
    texto = nombre.lower()
    for palabras, icono, color in _REGLAS:
        for palabra in palabras:
            if palabra in texto:
                return icono, color
    return ICONO_POR_DEFECTO
