from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Especialidad, Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ("username", "first_name", "last_name", "rol", "especialidad", "is_active")
    list_filter = ("rol", "especialidad", "is_active")
    fieldsets = UserAdmin.fieldsets + (
        ("Centro TEA", {"fields": ("rol", "especialidad", "telefono", "titulo_profesional", "debe_cambiar_password")}),
    )


@admin.register(Especialidad)
class EspecialidadAdmin(admin.ModelAdmin):
    list_display = ("nombre", "color", "activa")
