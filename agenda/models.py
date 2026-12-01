from django.conf import settings
from django.db import models

from pacientes.models import Paciente


class Cita(models.Model):
    class Lugar(models.TextChoices):
        CENTRO = "CENTRO", "En el Centro"
        ESTABLECIMIENTO = "ESTABLECIMIENTO", "Establecimiento Educacional"
        DOMICILIO = "DOMICILIO", "Visita Domiciliaria / Terreno"
        OTRO = "OTRO", "Otro"

    class EstadoAsistencia(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente"
        ASISTIO = "ASISTIO", "Asistió"
        NO_ASISTIO = "NO_ASISTIO", "No asistió"
        REPROGRAMADA = "REPROGRAMADA", "Reprogramada / Justificada"

    paciente = models.ForeignKey(Paciente, on_delete=models.CASCADE, related_name="citas")
    profesionales = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="citas",
        limit_choices_to={"rol": "MEDICO"},
        help_text="Seleccione 2 profesionales para una sesión dupla / conjunta.",
    )
    fecha = models.DateField()
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    lugar = models.CharField(max_length=20, choices=Lugar.choices, default=Lugar.CENTRO)

    estado_asistencia = models.CharField(
        max_length=20, choices=EstadoAsistencia.choices, default=EstadoAsistencia.PENDIENTE
    )
    notas = models.CharField(max_length=255, blank=True)

    confirmado_por_cuidador = models.BooleanField(default=False)
    fecha_confirmacion = models.DateTimeField(null=True, blank=True)

    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="citas_creadas"
    )
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Cita"
        verbose_name_plural = "Citas"
        ordering = ["fecha", "hora_inicio"]

    def __str__(self):
        return f"{self.paciente} - {self.fecha} {self.hora_inicio}"

    @property
    def es_dupla(self):
        return self.profesionales.count() >= 2

    @property
    def especialidades(self):
        from accounts.models import Especialidad

        return Especialidad.objects.filter(profesionales__in=self.profesionales.all()).distinct()

    @property
    def tiene_evolucion(self):
        return hasattr(self, "evolucion")
