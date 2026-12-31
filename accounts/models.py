from django.contrib.auth.models import AbstractUser
from django.db import models


class Especialidad(models.Model):
    """Catálogo de especialidades clínicas, con su color para la agenda."""

    class Color(models.TextChoices):
        VERDE = "verde", "Verde"
        NARANJA = "naranja", "Naranja"
        ROJO = "rojo", "Rojo"
        AZUL = "azul", "Azul"
        MORADO = "morado", "Morado"

    nombre = models.CharField(max_length=80, unique=True)
    color = models.CharField(max_length=10, choices=Color.choices, default=Color.AZUL)
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Especialidad"
        verbose_name_plural = "Especialidades"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre

    @property
    def hex_color(self):
        return {
            "verde": "#50a39e",
            "naranja": "#fbb244",
            "rojo": "#fd7d6f",
            "azul": "#2f7fb8",
            "morado": "#8e7dc9",
        }.get(self.color, "#145785")


class Usuario(AbstractUser):
    """Usuario de la plataforma: Administrador o Médico/Profesional.

    Los pacientes no inician sesión; sus datos viven en la app `pacientes`.
    """

    class Rol(models.TextChoices):
        ADMIN = "ADMIN", "Administrador"
        MEDICO = "MEDICO", "Médico / Profesional"

    rol = models.CharField(max_length=10, choices=Rol.choices, default=Rol.MEDICO)
    especialidad = models.ForeignKey(
        Especialidad,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="profesionales",
        help_text="Solo aplica a usuarios con rol Médico / Profesional.",
    )
    telefono = models.CharField(max_length=20, blank=True)
    titulo_profesional = models.CharField(max_length=120, blank=True, help_text="Ej: Terapeuta Ocupacional")
    debe_cambiar_password = models.BooleanField(default=True)
    es_coordinadora_programa = models.BooleanField(
        default=False,
        verbose_name="Coordinadora del programa",
        help_text="Marca a la Terapeuta Ocupacional a cargo del programa.",
    )

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"

    def __str__(self):
        return self.get_full_name() or self.username

    @property
    def es_admin(self):
        return self.rol == self.Rol.ADMIN

    @property
    def es_medico(self):
        return self.rol == self.Rol.MEDICO

    @property
    def puede_agregar_pacientes(self):
        return self.es_admin or self.es_medico

    @property
    def profesion_display(self):
        """Lo que se muestra como "profesión" del usuario en la interfaz."""
        if self.titulo_profesional:
            return self.titulo_profesional
        if self.especialidad:
            return self.especialidad.nombre
        return self.get_rol_display()
