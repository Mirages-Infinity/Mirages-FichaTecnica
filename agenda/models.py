from datetime import time

from django.conf import settings
from django.db import models

from pacientes.models import Paciente


class EstadoAsistencia(models.TextChoices):
    PENDIENTE = "PENDIENTE", "Pendiente"
    ASISTIO = "ASISTIO", "Asistió"
    NO_ASISTIO = "NO_ASISTIO", "No asistió"
    REPROGRAMADA = "REPROGRAMADA", "Reprogramada / Justificada"


class Destinatario(models.TextChoices):
    NINO = "NINO", "Niño/a"
    CUIDADOR = "CUIDADOR", "Cuidador/a"


HORARIO_GLOBAL_INICIO = time(8, 0)
HORARIO_GLOBAL_FIN = time(17, 0)


class Cita(models.Model):
    class Lugar(models.TextChoices):
        CENTRO = "CENTRO", "En el Centro"
        ESTABLECIMIENTO = "ESTABLECIMIENTO", "Establecimiento Educacional"
        DOMICILIO = "DOMICILIO", "Visita Domiciliaria / Terreno"
        OTRO = "OTRO", "Otro"

    class Sala(models.TextChoices):
        BOX_3 = "BOX_3", "Box 3"
        BOX_4 = "BOX_4", "Box 4"
        SALA_CALMA = "SALA_CALMA", "Sala de la Calma"
        SALA_ESTIMULACION = "SALA_ESTIMULACION", "Sala de Estimulación"

    # Mantenemos el choices aquí también para no romper código/migraciones que lo referencian como Cita.EstadoAsistencia
    EstadoAsistencia = EstadoAsistencia
    Destinatario = Destinatario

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
    sala = models.CharField(max_length=20, choices=Sala.choices, default=Sala.BOX_3)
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
    destinatario = models.CharField(
        max_length=10,
        choices=Destinatario.choices,
        default=Destinatario.NINO,
        verbose_name="Sesión para",
        help_text="Indica si esta sesión es para el niño/a o para su cuidador/a.",
    )
    confirmado_por_cuidador = models.BooleanField(default=False)
    fecha_confirmacion = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Asistencia"
        verbose_name_plural = "Asistencias"
        unique_together = ("cita", "paciente")

    def __str__(self):
        return f"{self.paciente} en {self.cita} - {self.get_estado_asistencia_display()}"


class HorarioProfesional(models.Model):
    """Horario semanal de atención de cada profesional (de no existir, se usa el horario global)."""

    class Dia(models.IntegerChoices):
        LUNES = 0, "Lunes"
        MARTES = 1, "Martes"
        MIERCOLES = 2, "Miércoles"
        JUEVES = 3, "Jueves"
        VIERNES = 4, "Viernes"
        SABADO = 5, "Sábado"
        DOMINGO = 6, "Domingo"

    profesional = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="horarios_atencion",
        limit_choices_to={"rol": "MEDICO"},
    )
    dia_semana = models.IntegerField(choices=Dia.choices)
    hora_inicio = models.TimeField(default=HORARIO_GLOBAL_INICIO)
    hora_fin = models.TimeField(default=HORARIO_GLOBAL_FIN)

    class Meta:
        verbose_name = "Horario de atención"
        verbose_name_plural = "Horarios de atención"
        unique_together = ("profesional", "dia_semana")
        ordering = ["profesional", "dia_semana"]

    def __str__(self):
        return f"{self.profesional} - {self.get_dia_semana_display()} {self.hora_inicio}-{self.hora_fin}"


class BloqueoHorario(models.Model):
    """Tramo en que un profesional no atiende pacientes (tareas administrativas, licencia, etc.)."""

    profesional = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bloqueos_horario",
        limit_choices_to={"rol": "MEDICO"},
    )
    fecha = models.DateField()
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    motivo = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name = "Bloqueo de horario"
        verbose_name_plural = "Bloqueos de horario"
        ordering = ["fecha", "hora_inicio"]

    def __str__(self):
        return f"{self.profesional} bloqueado el {self.fecha} {self.hora_inicio}-{self.hora_fin}"


def horario_de(profesional, dia_semana):
    """Horario de atención del profesional ese día (o el horario global 8-17h si no lo personalizó)."""
    horario = HorarioProfesional.objects.filter(profesional=profesional, dia_semana=dia_semana).first()
    if horario:
        return horario.hora_inicio, horario.hora_fin
    return HORARIO_GLOBAL_INICIO, HORARIO_GLOBAL_FIN
