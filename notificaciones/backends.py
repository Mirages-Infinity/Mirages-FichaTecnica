"""Capa de envío de WhatsApp.

El centro aún no contrata un proveedor de WhatsApp Business. Para no bloquear
el resto de la plataforma, el envío de mensajes se hizo "enchufable":

 - `ConsolaWhatsAppBackend` (por defecto): no envía nada real, solo deja
   registrado el mensaje como "SIMULADO" en la base de datos y lo imprime
   en consola. Así se puede probar todo el flujo de recordatorios ahora.
 - `TwilioWhatsAppBackend` / `MetaCloudWhatsAppBackend`: listos para activar
   el día que tengan una cuenta contratada, solo completando las variables
   de entorno en el archivo .env y cambiando WHATSAPP_BACKEND.

Para cambiar de backend no hay que tocar ninguna vista ni modelo: solo la
variable WHATSAPP_BACKEND en el .env.
"""

from __future__ import annotations

from django.conf import settings
from django.utils import timezone
from django.utils.module_loading import import_string


class WhatsAppBackendBase:
    """Interfaz común que deben cumplir todos los backends de envío."""

    def enviar(self, telefono: str, mensaje: str) -> tuple[bool, str]:
        """Debe devolver (ok, detalle). `ok=False` deja el recordatorio como FALLIDO."""
        raise NotImplementedError


class ConsolaWhatsAppBackend(WhatsAppBackendBase):
    """Backend por defecto: no envía nada real, solo simula y deja registro."""

    def enviar(self, telefono: str, mensaje: str) -> tuple[bool, str]:
        print(f"[WhatsApp SIMULADO] Para: {telefono}\n{mensaje}\n")
        return True, "simulado"


class TwilioWhatsAppBackend(WhatsAppBackendBase):
    """Backend real usando Twilio. Requiere las credenciales en el .env."""

    def enviar(self, telefono: str, mensaje: str) -> tuple[bool, str]:
        if not (settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN and settings.TWILIO_WHATSAPP_FROM):
            return False, "Faltan credenciales de Twilio en el archivo .env"
        try:
            from twilio.rest import Client  # type: ignore
        except ImportError:
            return False, "Falta instalar el paquete 'twilio' (pip install twilio)"

        try:
            client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            client.messages.create(
                from_=f"whatsapp:{settings.TWILIO_WHATSAPP_FROM}",
                to=f"whatsapp:{telefono}",
                body=mensaje,
            )
            return True, "enviado via Twilio"
        except Exception as exc:  # pragma: no cover - depende de servicio externo
            return False, str(exc)


class MetaCloudWhatsAppBackend(WhatsAppBackendBase):
    """Backend real usando la API oficial de WhatsApp Business (Meta Cloud API)."""

    def enviar(self, telefono: str, mensaje: str) -> tuple[bool, str]:
        if not (settings.META_WHATSAPP_TOKEN and settings.META_WHATSAPP_PHONE_ID):
            return False, "Faltan credenciales de Meta Cloud API en el archivo .env"
        try:
            import requests  # type: ignore
        except ImportError:
            return False, "Falta instalar el paquete 'requests' (pip install requests)"

        url = f"https://graph.facebook.com/v19.0/{settings.META_WHATSAPP_PHONE_ID}/messages"
        headers = {"Authorization": f"Bearer {settings.META_WHATSAPP_TOKEN}"}
        payload = {
            "messaging_product": "whatsapp",
            "to": telefono,
            "type": "text",
            "text": {"body": mensaje},
        }
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=15)
            if resp.status_code in (200, 201):
                return True, "enviado via Meta Cloud API"
            return False, f"Error {resp.status_code}: {resp.text}"
        except Exception as exc:  # pragma: no cover - depende de servicio externo
            return False, str(exc)


def obtener_backend() -> WhatsAppBackendBase:
    clase = import_string(settings.WHATSAPP_BACKEND)
    return clase()


def enviar_recordatorio(recordatorio) -> None:
    """Envía (o simula) un recordatorio y actualiza su estado."""
    from .models import RecordatorioWhatsApp

    backend = obtener_backend()
    ok, detalle = backend.enviar(recordatorio.telefono_destino, recordatorio.mensaje)

    if ok:
        recordatorio.estado = (
            RecordatorioWhatsApp.Estado.SIMULADO
            if isinstance(backend, ConsolaWhatsAppBackend)
            else RecordatorioWhatsApp.Estado.ENVIADO
        )
        recordatorio.enviado_en = timezone.now()
    else:
        recordatorio.estado = RecordatorioWhatsApp.Estado.FALLIDO
        recordatorio.detalle_error = detalle[:255]

    recordatorio.save()
