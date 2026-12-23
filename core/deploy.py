"""Webhook para despliegue automático: GitHub llama a esta vista en cada
push a main, y el servidor actualiza su propio código (git pull),
aplica migraciones, recolecta estáticos y se recarga a sí mismo."""

import hashlib
import hmac
import subprocess
import sys

from django.conf import settings
from django.http import HttpResponse, HttpResponseForbidden
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST


def _firma_valida(request):
    secreto = getattr(settings, "GITHUB_WEBHOOK_SECRET", "")
    firma = request.headers.get("X-Hub-Signature-256", "")
    if not secreto or not firma.startswith("sha256="):
        return False
    esperada = "sha256=" + hmac.new(secreto.encode(), request.body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(firma, esperada)


def _ejecutar(*args):
    resultado = subprocess.run(
        args, cwd=str(settings.BASE_DIR), capture_output=True, text=True, timeout=120
    )
    return f"$ {' '.join(args)}\n{resultado.stdout}{resultado.stderr}\n"


@csrf_exempt
@require_POST
def deploy_webhook(request):
    if not _firma_valida(request):
        return HttpResponseForbidden("Firma invalida")

    salida = []
    salida.append(_ejecutar("git", "pull", "origin", "main"))
    salida.append(_ejecutar(sys.executable, "manage.py", "migrate", "--noinput"))
    salida.append(_ejecutar(sys.executable, "manage.py", "collectstatic", "--noinput"))

    token = getattr(settings, "PYTHONANYWHERE_API_TOKEN", "")
    usuario = getattr(settings, "PYTHONANYWHERE_USERNAME", "")
    dominio = getattr(settings, "PYTHONANYWHERE_DOMAIN", "")
    if token and usuario and dominio:
        import requests

        url = f"https://www.pythonanywhere.com/api/v0/user/{usuario}/webapps/{dominio}/reload/"
        try:
            respuesta = requests.post(url, headers={"Authorization": f"Token {token}"}, timeout=30)
            salida.append(f"Reload API: {respuesta.status_code}\n")
        except requests.RequestException as error:
            salida.append(f"Reload API fallo: {error}\n")

    return HttpResponse("\n".join(salida), content_type="text/plain")
