from django import template
from academico.icons import icono_asignatura

register = template.Library()


@register.simple_tag
def icono_curso(curso):
    """Devuelve la clase FontAwesome del ícono para un curso/asignatura."""
    nombre = ''
    if getattr(curso, 'asignatura', None):
        nombre = curso.asignatura.nombre
    else:
        nombre = getattr(curso, 'nombre', '')
    icono, _color = icono_asignatura(nombre)
    return icono


@register.simple_tag
def color_curso(curso):
    """Devuelve el color hex asociado al ícono del curso/asignatura."""
    nombre = ''
    if getattr(curso, 'asignatura', None):
        nombre = curso.asignatura.nombre
    else:
        nombre = getattr(curso, 'nombre', '')
    _icono, color = icono_asignatura(nombre)
    return color
