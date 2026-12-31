from django.contrib import admin

from .models import ReporteProblema


@admin.register(ReporteProblema)
class ReporteProblemaAdmin(admin.ModelAdmin):
    list_display = ("titulo", "reportado_por", "estado", "creado_en")
    list_filter = ("estado",)
    search_fields = ("titulo", "descripcion")
