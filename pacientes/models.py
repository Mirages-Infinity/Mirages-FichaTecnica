from datetime import date

from django.conf import settings
from django.db import models


class Diagnostico(models.Model):
    """Catálogo editable de diagnósticos (el administrador lo gestiona desde la plataforma)."""

    nombre = models.CharField(max_length=150, unique=True)

    class Meta:
        verbose_name = "Diagnóstico"
        verbose_name_plural = "Diagnósticos"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Paciente(models.Model):
    class Estado(models.TextChoices):
        EN_INTERVENCION = "EN_INTERVENCION", "En intervención"
        EN_SEGUIMIENTO = "EN_SEGUIMIENTO", "En seguimiento"

    class GradoTDAH(models.TextChoices):
        I = "I", "Grado I"
        II = "II", "Grado II"
        III = "III", "Grado III"

    nombre_completo = models.CharField(max_length=180)
    rut = models.CharField(max_length=15, unique=True, help_text="Ej: 12.345.678-9")
    fecha_nacimiento = models.DateField()
    diagnosticos = models.ManyToManyField(Diagnostico, blank=True, related_name="pacientes")
    grado_tdah = models.CharField(
        max_length=3,
        choices=GradoTDAH.choices,
        blank=True,
        verbose_name="Grado de TDAH",
        help_text="Solo si el diagnóstico incluye TDAH.",
    )

    nombre_cuidador = models.CharField(max_length=180, verbose_name="Nombre del cuidador/a responsable")
    rut_cuidador = models.CharField(
        max_length=15, blank=True, verbose_name="RUT del cuidador/a", help_text="Ej: 12.345.678-9"
    )
    telefono_cuidador = models.CharField(
        max_length=20,
        verbose_name="Teléfono de contacto (WhatsApp)",
        help_text="Incluir código de país, ej: +56 9 1234 5678",
    )

    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.EN_INTERVENCION)

    direccion = models.CharField(max_length=255, blank=True)
    establecimiento_educacional = models.CharField(max_length=180, blank=True)
    observaciones_generales = models.TextField(blank=True)

    activo = models.BooleanField(default=True)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="pacientes_creados"
    )
    fecha_ingreso = models.DateField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Paciente"
        verbose_name_plural = "Pacientes"
        ordering = ["nombre_completo"]

    def __str__(self):
        return self.nombre_completo

    @property
    def edad(self):
        hoy = date.today()
        nacimiento = self.fecha_nacimiento
        años = hoy.year - nacimiento.year - (
            (hoy.month, hoy.day) < (nacimiento.month, nacimiento.day)
        )
        return años
