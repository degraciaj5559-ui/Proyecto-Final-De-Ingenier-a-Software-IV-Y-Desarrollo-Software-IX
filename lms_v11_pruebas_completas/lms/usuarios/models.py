from django.contrib.auth.models import AbstractUser
from django.db import models


class Rol(models.Model):
    """Catálogo de roles del sistema (normalizado a 3FN: reemplaza el
    CharField con choices fijos en código por una tabla de datos,
    permitiendo agregar/editar roles sin tocar código)."""
    codigo = models.CharField(max_length=20, primary_key=True)
    nombre = models.CharField(max_length=50)
    descripcion = models.CharField(max_length=200, blank=True)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = 'Rol'
        verbose_name_plural = 'Roles'
        ordering = ['orden', 'nombre']

    def __str__(self):
        return self.nombre


class Usuario(AbstractUser):
    rol = models.ForeignKey(
        Rol, on_delete=models.PROTECT,
        related_name='usuarios',
        default='estudiante',
        verbose_name='Rol'
    )
    foto_perfil = models.ImageField(upload_to='perfiles/', null=True, blank=True)
    telefono = models.CharField(max_length=20, blank=True)
    direccion = models.TextField(blank=True)
    fecha_nacimiento = models.DateField(null=True, blank=True)
    anios_experiencia = models.PositiveSmallIntegerField(
        null=True, blank=True,
        verbose_name='Años de experiencia',
        help_text='Solo aplica a docentes: años de experiencia impartiendo clases.'
    )
    especialidad = models.CharField(
        max_length=150, blank=True,
        verbose_name='Especialidad / área docente',
        help_text='Solo aplica a docentes: área o especialidad principal (ej: Bases de Datos).'
    )
    carrera = models.ForeignKey(
        'academico.Carrera', on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='estudiantes',
        verbose_name='Carrera',
        help_text='Solo aplica a estudiantes: carrera oficial a la que pertenece (define su '
                   'listado por facultad/carrera, independiente de en qué cursos se matricule).'
    )
    codigo_estudiante = models.CharField(
        max_length=20, blank=True,
        verbose_name='Código de estudiante',
        help_text='Código institucional del estudiante (ej. 8-123-456), usado en kárdex y constancias.'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_rol_display()})"

    def get_rol_display(self):
        """Compatibilidad: antes 'rol' era un CharField con choices y
        Django generaba este método automáticamente. Ahora 'rol' es FK
        al catálogo Rol, así que lo definimos manualmente."""
        return self.rol.nombre if self.rol_id else ''

    def is_estudiante(self):
        # Se compara contra rol_id (el código, sin disparar una consulta
        # a la tabla Rol) para mantener el mismo comportamiento de antes.
        return self.rol_id == 'estudiante'

    def is_docente(self):
        return self.rol_id == 'docente'

    def is_administrador(self):
        return self.rol_id == 'administrador'

    def get_facultad(self):
        """Facultad del estudiante, derivada de su carrera oficial."""
        if self.carrera_id:
            return self.carrera.facultad
        return None
