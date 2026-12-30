from django.contrib import admin

from .models import Diagnostico, Paciente


@admin.register(Paciente)
class PacienteAdmin(admin.ModelAdmin):
    list_display = ("nombre_completo", "rut", "estado", "grado_tea", "nombre_cuidador", "telefono_cuidador", "activo")
    list_filter = ("estado", "grado_tea", "activo")
    search_fields = ("nombre_completo", "rut", "nombre_cuidador")


@admin.register(Diagnostico)
class DiagnosticoAdmin(admin.ModelAdmin):
    search_fields = ("nombre",)
