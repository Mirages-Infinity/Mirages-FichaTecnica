"""Carga datos iniciales básicos para poder usar la plataforma desde cero:
- Las 4 especialidades mencionadas en los requerimientos.
- Deja el superusuario existente con rol Administrador dentro de la plataforma.

Uso: python manage.py seed_inicial
"""

from django.core.management.base import BaseCommand

from accounts.models import Especialidad, Usuario


class Command(BaseCommand):
    help = "Crea las especialidades base y ajusta el superusuario como Administrador de la plataforma."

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

        actualizados = Usuario.objects.filter(is_superuser=True).update(
            rol=Usuario.Rol.ADMIN, debe_cambiar_password=False
        )
        if actualizados:
            self.stdout.write(self.style.SUCCESS(f"{actualizados} superusuario(s) configurado(s) como Administrador."))

        self.stdout.write(self.style.SUCCESS("Datos iniciales listos."))
