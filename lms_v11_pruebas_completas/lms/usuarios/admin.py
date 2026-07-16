from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, Rol


@admin.register(Rol)
class RolAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'orden']
    search_fields = ['codigo', 'nombre']


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ['username', 'get_full_name', 'email', 'rol', 'carrera', 'is_active']
    list_filter = ['rol', 'carrera', 'is_active']
    search_fields = ['username', 'first_name', 'last_name', 'email', 'codigo_estudiante']
    fieldsets = UserAdmin.fieldsets + (
        ('Información adicional', {
            'fields': ('rol', 'foto_perfil', 'telefono', 'direccion', 'fecha_nacimiento',
                       'anios_experiencia', 'especialidad', 'carrera', 'codigo_estudiante')
        }),
    )
