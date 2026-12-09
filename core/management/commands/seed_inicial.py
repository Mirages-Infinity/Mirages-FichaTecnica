"""Carga datos iniciales básicos para poder usar la plataforma desde cero:
- Las 4 especialidades mencionadas en los requerimientos.
- El usuario Administrador (su RUT es el usuario de acceso).

Uso: python manage.py seed_inicial
"""

from django.core.management.base import BaseCommand

from accounts.models import Especialidad, Usuario
from core.rut import formatear_rut

RUT_ADMIN = "19.845.347-1"
PASSWORD_ADMIN_INICIAL = "admin123"


class Command(BaseCommand):
    help = "Crea las especialidades base y el usuario Administrador inicial."

    def handle(self, *args, **options):
        especialidades = [
            ("Terapia Ocupacional", Especialidad.Color.VERDE),
            ("Fonoaudiología", Especialidad.Color.NARANJA),
            ("Educación Diferencial", Especialidad.Color.ROJO),
            ("Psicología", Especialidad.Color.AZUL),
        ]
        for nombre, color in especialidades:
            especialidad, creada = Especialidad.objects.get_or_create(nombre=nombre, defaults={"color": color})
            if creada:
                self.stdout.write(self.style.SUCCESS(f"Especialidad creada: {nombre}"))

        rut_admin = formatear_rut(RUT_ADMIN)
        admin, creado = Usuario.objects.get_or_create(
            username=rut_admin,
            defaults={
                "first_name": "Administrador",
                "last_name": "Casa TEA",
                "rol": Usuario.Rol.ADMIN,
                "is_staff": True,
                "is_superuser": True,
                "debe_cambiar_password": False,
            },
        )
        if creado:
            admin.set_password(PASSWORD_ADMIN_INICIAL)
            admin.save()
            self.stdout.write(self.style.SUCCESS(f"Usuario Administrador creado ({rut_admin})."))
        else:
            self.stdout.write(f"El usuario Administrador ({rut_admin}) ya existía, no se modificó.")

        self.stdout.write(self.style.SUCCESS("Datos iniciales listos."))
