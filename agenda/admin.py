from django.contrib import admin

from .models import AsistenciaCita, BloqueoHorario, Cita, HorarioProfesional


class AsistenciaCitaInline(admin.TabularInline):
    model = AsistenciaCita
    extra = 0


@admin.register(Cita)
class CitaAdmin(admin.ModelAdmin):
    list_display = ("fecha", "hora_inicio", "hora_fin", "sala", "lugar")
    list_filter = ("lugar", "sala", "fecha")
    filter_horizontal = ("profesionales",)
    inlines = [AsistenciaCitaInline]


@admin.register(AsistenciaCita)
class AsistenciaCitaAdmin(admin.ModelAdmin):
    list_display = ("cita", "paciente", "estado_asistencia", "destinatario")
    list_filter = ("estado_asistencia", "destinatario")


@admin.register(HorarioProfesional)
class HorarioProfesionalAdmin(admin.ModelAdmin):
    list_display = ("profesional", "dia_semana", "hora_inicio", "hora_fin")
    list_filter = ("dia_semana",)


@admin.register(BloqueoHorario)
class BloqueoHorarioAdmin(admin.ModelAdmin):
    list_display = ("profesional", "fecha", "hora_inicio", "hora_fin", "motivo")
    list_filter = ("fecha",)
