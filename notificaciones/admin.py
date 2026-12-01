from django.contrib import admin

from .models import RecordatorioWhatsApp


@admin.register(RecordatorioWhatsApp)
class RecordatorioWhatsAppAdmin(admin.ModelAdmin):
    list_display = ("cita", "telefono_destino", "estado", "creado_en")
    list_filter = ("estado",)
