from django.conf import settings
from django.db import models


class ReporteProblema(models.Model):
    """Reporte de un problema de la plataforma, enviado por un médico/profesional al administrador."""

    class Estado(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente"
        EN_REVISION = "EN_REVISION", "En revisión"
        RESUELTO = "RESUELTO", "Resuelto"

    reportado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reportes_problema",
    )
    titulo = models.CharField(max_length=150)
    descripcion = models.TextField()
    pagina = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="¿En qué parte de la plataforma?",
        help_text="Por ejemplo: 'Agendar cita' o 'Ficha de un paciente' (opcional).",
    )
    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.PENDIENTE)
    creado_en = models.DateTimeField(auto_now_add=True)
    resuelto_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Reporte de problema"
        verbose_name_plural = "Reportes de problemas"
        ordering = ["-creado_en"]

    def __str__(self):
        return self.titulo
