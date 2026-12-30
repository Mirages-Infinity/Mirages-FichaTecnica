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
        ABANDONO = "ABANDONO", "Abandono"

    class GradoTEA(models.TextChoices):
        I = "I", "Grado I"
        II = "II", "Grado II"
        III = "III", "Grado III"

    class Parentesco(models.TextChoices):
        MADRE = "MADRE", "Madre"
        PADRE = "PADRE", "Padre"
        ABUELA = "ABUELA", "Abuela"
        ABUELO = "ABUELO", "Abuelo"
        TIO_TIA = "TIO_TIA", "Tío/a"
        HERMANO_HERMANA = "HERMANO_HERMANA", "Hermano/a"
        TUTOR_LEGAL = "TUTOR_LEGAL", "Tutor/a legal"
        OTRO = "OTRO", "Otro"

    COLOR_GRADO_TEA = {
        GradoTEA.I: ("verde", "#50a39e"),
        GradoTEA.II: ("naranja", "#fbb244"),
        GradoTEA.III: ("rojo", "#fd7d6f"),
    }

    nombre_completo = models.CharField(max_length=180)
    rut = models.CharField(max_length=15, unique=True, help_text="Ej: 12.345.678-9")
    fecha_nacimiento = models.DateField()
    diagnosticos = models.ManyToManyField(Diagnostico, blank=True, related_name="pacientes")
    diagnostico_otro_detalle = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Especificar otro diagnóstico",
        help_text="Solo si el diagnóstico seleccionado incluye 'Otros'.",
    )
    grado_tea = models.CharField(
        max_length=3,
        choices=GradoTEA.choices,
        blank=True,
        verbose_name="Grado TEA",
        help_text="Grado de apoyo del diagnóstico de TEA (I, II o III).",
    )

    nombre_cuidador = models.CharField(max_length=180, verbose_name="Nombre del cuidador/a responsable")
    rut_cuidador = models.CharField(
        max_length=15, blank=True, verbose_name="RUT del cuidador/a", help_text="Ej: 12.345.678-9"
    )
    parentesco_cuidador = models.CharField(
        max_length=20,
        choices=Parentesco.choices,
        blank=True,
        verbose_name="Parentesco del cuidador/a",
    )
    parentesco_cuidador_otro = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Especificar parentesco",
        help_text="Solo si el parentesco seleccionado es 'Otro'.",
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

    @property
    def color_grado_tea(self):
        return self.COLOR_GRADO_TEA.get(self.grado_tea, (None, None))[0]

    @property
    def hex_grado_tea(self):
        return self.COLOR_GRADO_TEA.get(self.grado_tea, (None, None))[1]

    @property
    def parentesco_cuidador_display(self):
        if self.parentesco_cuidador == self.Parentesco.OTRO:
            return self.parentesco_cuidador_otro or self.get_parentesco_cuidador_display()
        return self.get_parentesco_cuidador_display()
