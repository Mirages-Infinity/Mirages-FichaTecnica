from django.contrib import admin

from .models import AsistenciaCita, Cita


class AsistenciaCitaInline(admin.TabularInline):
    model = AsistenciaCita
    extra = 0


@admin.register(Cita)
class CitaAdmin(admin.ModelAdmin):
    list_display = ("fecha", "hora_inicio", "hora_fin", "lugar")
    list_filter = ("lugar", "fecha")
    filter_horizontal = ("profesionales",)
    inlines = [AsistenciaCitaInline]


@admin.register(AsistenciaCita)
class AsistenciaCitaAdmin(admin.ModelAdmin):
    list_display = ("cita", "paciente", "estado_asistencia")
    list_filter = ("estado_asistencia",)
