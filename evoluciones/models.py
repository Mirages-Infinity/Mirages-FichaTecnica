from django.conf import settings
from django.db import models

from agenda.models import Cita, Destinatario
from pacientes.models import Paciente


def ruta_adjunto(instance, filename):
    paciente_id = instance.evolucion.paciente_id
    return f"evoluciones/paciente_{paciente_id}/{filename}"


class Evolucion(models.Model):
    class Lugar(models.TextChoices):
        CENTRO = "CENTRO", "En el Centro"
        ESTABLECIMIENTO = "ESTABLECIMIENTO", "Establecimiento Educacional"
        DOMICILIO = "DOMICILIO", "Visita Domiciliaria / Terreno"
        OTRO = "OTRO", "Otro"

    paciente = models.ForeignKey(Paciente, on_delete=models.CASCADE, related_name="evoluciones")
    cita = models.ForeignKey(
        Cita, null=True, blank=True, on_delete=models.SET_NULL, related_name="evoluciones_sesion"
    )
    profesionales = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name="evoluciones", limit_choices_to={"rol": "MEDICO"}
    )
    destinatario = models.CharField(
        max_length=10,
        choices=Destinatario.choices,
        default=Destinatario.NINO,
        verbose_name="Esta ficha es de",
    )

    fecha_atencion = models.DateField()
    hora_atencion = models.TimeField()
    lugar = models.CharField(max_length=20, choices=Lugar.choices, default=Lugar.CENTRO)
    descripcion = models.TextField(
        verbose_name="Descripción de la sesión",
        help_text="Objetivos trabajados, avances y observaciones.",
    )

    registrado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="evoluciones_registradas"
    )
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Ficha de evolución"
        verbose_name_plural = "Fichas de evolución"
        ordering = ["-fecha_atencion", "-hora_atencion"]

    def __str__(self):
        return f"Evolución {self.paciente} - {self.fecha_atencion}"


class Adjunto(models.Model):
    evolucion = models.ForeignKey(Evolucion, on_delete=models.CASCADE, related_name="adjuntos")
    archivo = models.FileField(upload_to=ruta_adjunto)
    nombre_original = models.CharField(max_length=255, blank=True)
    subido_por = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    subido_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Archivo adjunto"
        verbose_name_plural = "Archivos adjuntos"

    def __str__(self):
        return self.nombre_original or self.archivo.name

    @property
    def es_imagen(self):
        return self.archivo.name.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp"))

    def save(self, *args, **kwargs):
        if not self.nombre_original and self.archivo:
            self.nombre_original = self.archivo.name
        super().save(*args, **kwargs)
