"""Busca citas dentro de las próximas N horas (WHATSAPP_HORAS_ANTES_RECORDATORIO)
cuyos pacientes todavía no tengan un recordatorio creado, y envía (o simula) el
mensaje a cada cuidador/a (una cita grupal genera un recordatorio por niño).

Modo de uso:
    python manage.py enviar_recordatorios

Para que los recordatorios salgan solos cada día, programar este comando con el
Programador de tareas de Windows (o un cron si se despliega en Linux) para que
se ejecute, por ejemplo, cada hora.
"""

from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from agenda.models import AsistenciaCita, Destinatario, EstadoAsistencia
from notificaciones.backends import enviar_recordatorio
from notificaciones.models import RecordatorioWhatsApp


class Command(BaseCommand):
    help = "Envía (o simula) los recordatorios de WhatsApp de las citas próximas."

    def handle(self, *args, **options):
        horas = settings.WHATSAPP_HORAS_ANTES_RECORDATORIO
        ahora = timezone.localtime()
        limite = ahora + timedelta(hours=horas)

        asistencias = (
            AsistenciaCita.objects.filter(
                cita__fecha__gte=ahora.date(),
                cita__fecha__lte=limite.date(),
                estado_asistencia=EstadoAsistencia.PENDIENTE,
            )
            .select_related("cita", "paciente")
            .prefetch_related("cita__profesionales")
        )

        enviados = 0
        for asistencia in asistencias:
            cita = asistencia.cita
            paciente = asistencia.paciente

            if RecordatorioWhatsApp.objects.filter(cita=cita, paciente=paciente).exists():
                continue

            inicio = timezone.make_aware(timezone.datetime.combine(cita.fecha, cita.hora_inicio))
            if not (ahora <= inicio <= limite):
                continue

            telefono = paciente.telefono_cuidador
            if not telefono:
                continue

            profesionales = ", ".join(p.get_full_name() or p.username for p in cita.profesionales.all())
            if asistencia.destinatario == Destinatario.CUIDADOR:
                mensaje = (
                    f"Hola {paciente.nombre_cuidador}, le recordamos su cita de apoyo el "
                    f"{cita.fecha.strftime('%d-%m-%Y')} a las {cita.hora_inicio.strftime('%H:%M')} "
                    f"con {profesionales}. Responda CONFIRMO para confirmar su asistencia."
                )
            else:
                mensaje = (
                    f"Hola {paciente.nombre_cuidador}, le recordamos la cita de "
                    f"{paciente.nombre_completo} el {cita.fecha.strftime('%d-%m-%Y')} "
                    f"a las {cita.hora_inicio.strftime('%H:%M')} con {profesionales}. "
                    f"Responda CONFIRMO para confirmar su asistencia."
                )

            recordatorio = RecordatorioWhatsApp.objects.create(
                cita=cita, paciente=paciente, telefono_destino=telefono, mensaje=mensaje
            )
            enviar_recordatorio(recordatorio)
            enviados += 1

        self.stdout.write(self.style.SUCCESS(f"Recordatorios procesados: {enviados}"))
