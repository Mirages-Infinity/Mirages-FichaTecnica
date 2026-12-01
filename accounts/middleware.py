from django.shortcuts import redirect
from django.urls import reverse


class ForzarCambioPasswordMiddleware:
    """Obliga a cambiar la contraseña inicial antes de usar el resto de la plataforma."""

    RUTAS_PERMITIDAS = {"accounts:cambiar_password", "accounts:logout"}

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        usuario = getattr(request, "user", None)
        if usuario and usuario.is_authenticated and getattr(usuario, "debe_cambiar_password", False):
            rutas_ok = [reverse(nombre) for nombre in self.RUTAS_PERMITIDAS]
            if not any(request.path.startswith(r) for r in rutas_ok) and not request.path.startswith("/static/"):
                return redirect("accounts:cambiar_password")
        return self.get_response(request)
