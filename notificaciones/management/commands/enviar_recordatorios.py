"""Busca citas dentro de las próximas N horas (WHATSAPP_HORAS_ANTES_RECORDATORIO)
que todavía no tengan un recordatorio creado, y envía (o simula) el mensaje.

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

from agenda.models import Cita
from notificaciones.backends import enviar_recordatorio
from notificaciones.models import RecordatorioWhatsApp


class Command(BaseCommand):
    help = "Envía (o simula) los recordatorios de WhatsApp de las citas próximas."

    def handle(self, *args, **options):
        horas = settings.WHATSAPP_HORAS_ANTES_RECORDATORIO
        ahora = timezone.localtime()
        limite = ahora + timedelta(hours=horas)

        citas = Cita.objects.filter(
            fecha__gte=ahora.date(),
            fecha__lte=limite.date(),
            estado_asistencia=Cita.EstadoAsistencia.PENDIENTE,
        ).exclude(recordatorios__isnull=False)

        enviados = 0
        for cita in citas:
            inicio = timezone.make_aware(
                timezone.datetime.combine(cita.fecha, cita.hora_inicio)
            )
            if not (ahora <= inicio <= limite):
                continue

            telefono = cita.paciente.telefono_cuidador
            if not telefono:
                continue

            profesionales = ", ".join(p.get_full_name() or p.username for p in cita.profesionales.all())
            mensaje = (
                f"Hola {cita.paciente.nombre_cuidador}, le recordamos la cita de "
                f"{cita.paciente.nombre_completo} el {cita.fecha.strftime('%d-%m-%Y')} "
                f"a las {cita.hora_inicio.strftime('%H:%M')} con {profesionales}. "
                f"Responda CONFIRMO para confirmar su asistencia."
            )

            recordatorio = RecordatorioWhatsApp.objects.create(
                cita=cita, telefono_destino=telefono, mensaje=mensaje
            )
            enviar_recordatorio(recordatorio)
            enviados += 1

        self.stdout.write(self.style.SUCCESS(f"Recordatorios procesados: {enviados}"))
