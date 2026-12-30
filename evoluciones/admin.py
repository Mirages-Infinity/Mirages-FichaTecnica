from django.contrib import admin

from .models import Adjunto, Evolucion


class AdjuntoInline(admin.TabularInline):
    model = Adjunto
    extra = 0


@admin.register(Evolucion)
class EvolucionAdmin(admin.ModelAdmin):
    list_display = ("paciente", "fecha_atencion", "hora_atencion", "lugar", "destinatario")
    list_filter = ("lugar", "destinatario", "fecha_atencion")
    filter_horizontal = ("profesionales",)
    inlines = [AdjuntoInline]
