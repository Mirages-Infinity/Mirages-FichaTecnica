from django.conf import settings
from django.db import models

from pacientes.models import Paciente


class EstadoAsistencia(models.TextChoices):
    PENDIENTE = "PENDIENTE", "Pendiente"
    ASISTIO = "ASISTIO", "Asistió"
    NO_ASISTIO = "NO_ASISTIO", "No asistió"
    REPROGRAMADA = "REPROGRAMADA", "Reprogramada / Justificada"


class Cita(models.Model):
    class Lugar(models.TextChoices):
        CENTRO = "CENTRO", "En el Centro"
        ESTABLECIMIENTO = "ESTABLECIMIENTO", "Establecimiento Educacional"
        DOMICILIO = "DOMICILIO", "Visita Domiciliaria / Terreno"
        OTRO = "OTRO", "Otro"

    # Mantenemos el choices aquí también para no romper código/migraciones que lo referencian como Cita.EstadoAsistencia
    EstadoAsistencia = EstadoAsistencia

    pacientes = models.ManyToManyField(
        Paciente,
        through="AsistenciaCita",
        related_name="citas",
        help_text="Uno o varios niños (sesión individual o grupal).",
    )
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
    notas = models.CharField(max_length=255, blank=True)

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
        nombres = ", ".join(p.nombre_completo for p in self.pacientes.all())
        return f"{nombres or 'Sin pacientes'} - {self.fecha} {self.hora_inicio}"

    @property
    def es_dupla(self):
        return self.profesionales.count() >= 2

    @property
    def es_grupal(self):
        return self.pacientes.count() > 1

    @property
    def especialidades(self):
        from accounts.models import Especialidad

        return Especialidad.objects.filter(profesionales__in=self.profesionales.all()).distinct()

    def asistencia_de(self, paciente):
        return self.asistencias.filter(paciente=paciente).first()

    def tiene_evolucion_de(self, paciente):
        return self.evoluciones_sesion.filter(paciente=paciente).exists()


class AsistenciaCita(models.Model):
    """Estado de asistencia de CADA niño dentro de una cita (individual o grupal)."""

    cita = models.ForeignKey(Cita, on_delete=models.CASCADE, related_name="asistencias")
    paciente = models.ForeignKey(Paciente, on_delete=models.CASCADE, related_name="asistencias_citas")
    estado_asistencia = models.CharField(
        max_length=20, choices=EstadoAsistencia.choices, default=EstadoAsistencia.PENDIENTE
    )
    confirmado_por_cuidador = models.BooleanField(default=False)
    fecha_confirmacion = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Asistencia"
        verbose_name_plural = "Asistencias"
        unique_together = ("cita", "paciente")

    def __str__(self):
        return f"{self.paciente} en {self.cita} - {self.get_estado_asistencia_display()}"
