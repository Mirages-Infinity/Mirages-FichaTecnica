from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def admin_requerido(view_func):
    """Solo usuarios con rol Administrador pueden entrar."""

    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.es_admin:
            messages.error(request, "No tienes permiso para acceder a esa sección.")
            return redirect("core:panel")
        return view_func(request, *args, **kwargs)

    return wrapper


def personal_requerido(view_func):
    """Administradores y médicos (cualquier usuario de la plataforma, nunca pacientes)."""

    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not (request.user.es_admin or request.user.es_medico):
            messages.error(request, "No tienes permiso para acceder a esa sección.")
            return redirect("accounts:login")
        return view_func(request, *args, **kwargs)

    return wrapper


def puede_agregar_pacientes_requerido(view_func):
    """Solo el administrador y la Coordinadora del programa pueden agregar pacientes nuevos."""

    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.puede_agregar_pacientes:
            messages.error(request, "Solo la Coordinadora del programa o un administrador pueden agregar pacientes nuevos.")
            return redirect("pacientes:lista")
        return view_func(request, *args, **kwargs)

    return wrapper
