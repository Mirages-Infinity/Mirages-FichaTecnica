from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST

from .decorators import admin_requerido
from .forms import CambiarPasswordForm, EspecialidadForm, LoginForm, MedicoForm
from .models import Especialidad, Usuario


class CentroLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        response = super().form_valid(form)
        if self.request.user.debe_cambiar_password:
            return redirect("accounts:cambiar_password")
        return response


class CentroLogoutView(LogoutView):
    next_page = "accounts:login"


def cambiar_password(request):
    if not request.user.is_authenticated:
        return redirect("accounts:login")

    if request.method == "POST":
        form = CambiarPasswordForm(request.user, request.POST)
        if form.is_valid():
            usuario = form.save(commit=False)
            usuario.debe_cambiar_password = False
            usuario.save()
            update_session_auth_hash(request, usuario)
            messages.success(request, "Tu contraseña se actualizó correctamente.")
            return redirect("core:panel")
    else:
        form = CambiarPasswordForm(request.user)

    return render(request, "accounts/cambiar_password.html", {"form": form})


@admin_requerido
def lista_medicos(request):
    medicos = Usuario.objects.filter(rol=Usuario.Rol.MEDICO).select_related("especialidad").order_by(
        "first_name", "last_name"
    )
    return render(request, "accounts/lista_medicos.html", {"medicos": medicos})


@admin_requerido
def crear_medico(request):
    if request.method == "POST":
        form = MedicoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Profesional creado correctamente.")
            return redirect("accounts:lista_medicos")
    else:
        form = MedicoForm()
    return render(request, "accounts/form_medico.html", {"form": form, "modo": "crear"})


@admin_requerido
def editar_medico(request, pk):
    medico = get_object_or_404(Usuario, pk=pk, rol=Usuario.Rol.MEDICO)
    if request.method == "POST":
        form = MedicoForm(request.POST, instance=medico)
        if form.is_valid():
            form.save()
            messages.success(request, "Datos del profesional actualizados.")
            return redirect("accounts:lista_medicos")
    else:
        form = MedicoForm(instance=medico)
    return render(request, "accounts/form_medico.html", {"form": form, "modo": "editar", "medico": medico})


@admin_requerido
def alternar_estado_medico(request, pk):
    medico = get_object_or_404(Usuario, pk=pk, rol=Usuario.Rol.MEDICO)
    medico.is_active = not medico.is_active
    medico.save(update_fields=["is_active"])
    estado = "activado" if medico.is_active else "desactivado"
    messages.success(request, f"Profesional {estado} correctamente.")
    return redirect("accounts:lista_medicos")


@admin_requerido
@require_POST
def eliminar_medico(request, pk):
    medico = get_object_or_404(Usuario, pk=pk, rol=Usuario.Rol.MEDICO)
    nombre = medico.get_full_name() or medico.username
    medico.delete()
    messages.success(request, f"Profesional {nombre} eliminado permanentemente.")
    return redirect("accounts:lista_medicos")


@admin_requerido
def lista_especialidades(request):
    especialidades = Especialidad.objects.annotate(total_profesionales=Count("profesionales"))
    if request.method == "POST":
        form = EspecialidadForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Especialidad creada.")
            return redirect("accounts:lista_especialidades")
    else:
        form = EspecialidadForm()
    return render(request, "accounts/lista_especialidades.html", {"especialidades": especialidades, "form": form})


@admin_requerido
def editar_especialidad(request, pk):
    especialidad = get_object_or_404(Especialidad, pk=pk)
    if request.method == "POST":
        form = EspecialidadForm(request.POST, instance=especialidad)
        if form.is_valid():
            form.save()
            messages.success(request, "Especialidad actualizada.")
            return redirect("accounts:lista_especialidades")
    else:
        form = EspecialidadForm(instance=especialidad)
    return render(request, "accounts/form_especialidad.html", {"form": form, "especialidad": especialidad})


@admin_requerido
@require_POST
def eliminar_especialidad(request, pk):
    especialidad = get_object_or_404(Especialidad, pk=pk)
    nombre = especialidad.nombre
    especialidad.delete()
    messages.success(request, f"Especialidad {nombre} eliminada. Los profesionales que la tenían quedaron sin especialidad asignada.")
    return redirect("accounts:lista_especialidades")
