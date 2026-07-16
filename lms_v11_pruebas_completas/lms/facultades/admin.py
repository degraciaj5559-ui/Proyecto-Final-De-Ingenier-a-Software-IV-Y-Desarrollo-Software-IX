from django.contrib import admin
from .models import Facultad

@admin.register(Facultad)
class FacultadAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'activa']
    search_fields = ['codigo', 'nombre']
