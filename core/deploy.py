"""Webhook para despliegue automático: GitHub llama a esta vista en cada
push a main, y el servidor actualiza su propio código (git pull),
aplica migraciones, recolecta estáticos y se recarga a sí mismo
(tocando el archivo WSGI, que PythonAnywhere vigila para reiniciar la app).

Nota: no se usa la API de recarga de PythonAnywhere porque, en la cuenta
gratuita, las apps web solo pueden salir a una lista blanca de dominios que
no incluye pythonanywhere.com, así que esa llamada siempre responde 403
cuando se hace desde dentro de la propia app."""

import hashlib
import hmac
import subprocess
from pathlib import Path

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

    python = getattr(settings, "DEPLOY_PYTHON", "") or "python3"

    salida = []
    salida.append(_ejecutar("git", "pull", "origin", "main"))
    salida.append(_ejecutar(python, "manage.py", "migrate", "--noinput"))
    salida.append(_ejecutar(python, "manage.py", "collectstatic", "--noinput"))

    wsgi_file = getattr(settings, "PYTHONANYWHERE_WSGI_FILE", "")
    if wsgi_file:
        try:
            Path(wsgi_file).touch()
            salida.append(f"Recarga solicitada (wsgi tocado: {wsgi_file})\n")
        except OSError as error:
            salida.append(f"No se pudo tocar el wsgi: {error}\n")

    return HttpResponse("\n".join(salida), content_type="text/plain")
