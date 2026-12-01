from django.contrib import admin

from .models import Cita


@admin.register(Cita)
class CitaAdmin(admin.ModelAdmin):
    list_display = ("paciente", "fecha", "hora_inicio", "hora_fin", "estado_asistencia", "lugar")
    list_filter = ("estado_asistencia", "lugar", "fecha")
    filter_horizontal = ("profesionales",)
