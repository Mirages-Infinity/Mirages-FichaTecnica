from django.db import models

from agenda.models import Cita
from pacientes.models import Paciente


class RecordatorioWhatsApp(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente"
        SIMULADO = "SIMULADO", "Simulado (sin envío real)"
        ENVIADO = "ENVIADO", "Enviado"
        FALLIDO = "FALLIDO", "Fallido"
        CONFIRMADO = "CONFIRMADO", "Confirmado por cuidador"

    cita = models.ForeignKey(Cita, on_delete=models.CASCADE, related_name="recordatorios")
    paciente = models.ForeignKey(
        Paciente, null=True, on_delete=models.CASCADE, related_name="recordatorios_whatsapp"
    )
    telefono_destino = models.CharField(max_length=20)
    mensaje = models.TextField()
    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.PENDIENTE)
    detalle_error = models.CharField(max_length=255, blank=True)

    creado_en = models.DateTimeField(auto_now_add=True)
    enviado_en = models.DateTimeField(null=True, blank=True)
    confirmado_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Recordatorio WhatsApp"
        verbose_name_plural = "Recordatorios WhatsApp"
        ordering = ["-creado_en"]

    def __str__(self):
        return f"Recordatorio {self.cita} -> {self.telefono_destino} ({self.estado})"
