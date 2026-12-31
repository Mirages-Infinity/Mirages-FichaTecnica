from datetime import date, timedelta

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import admin_requerido, personal_requerido
from accounts.models import Usuario
from agenda.models import Cita
from pacientes.models import Paciente

from .forms import ReporteProblemaForm
from .models import ReporteProblema


@personal_requerido
def panel(request):
    usuario = request.user
    hoy = date.today()
    en_7_dias = hoy + timedelta(days=7)

    citas_hoy = Cita.objects.filter(fecha=hoy).prefetch_related("pacientes", "profesionales", "asistencias")
    if usuario.es_medico:
        citas_hoy = citas_hoy.filter(profesionales=usuario)

    proximas_citas = (
        Cita.objects.filter(fecha__gt=hoy, fecha__lte=en_7_dias)
        .prefetch_related("pacientes", "profesionales", "asistencias")
        .order_by("fecha", "hora_inicio")
    )
    if usuario.es_medico:
        proximas_citas = proximas_citas.filter(profesionales=usuario)

    contexto = {
        "citas_hoy": citas_hoy.order_by("hora_inicio"),
        "proximas_citas": proximas_citas[:8],
    }

    if usuario.es_admin:
        contexto.update(
            {
                "total_pacientes": Paciente.objects.filter(activo=True).count(),
                "total_en_intervencion": Paciente.objects.filter(
                    activo=True, estado=Paciente.Estado.EN_INTERVENCION
                ).count(),
                "total_en_seguimiento": Paciente.objects.filter(
                    activo=True, estado=Paciente.Estado.EN_SEGUIMIENTO
                ).count(),
                "total_medicos": Usuario.objects.filter(rol=Usuario.Rol.MEDICO, is_active=True).count(),
            }
        )

    return render(request, "core/panel.html", contexto)


@personal_requerido
def reportar_problema(request):
    if request.method == "POST":
        form = ReporteProblemaForm(request.POST)
        if form.is_valid():
            reporte = form.save(commit=False)
            reporte.reportado_por = request.user
            reporte.save()
            messages.success(request, "Gracias, tu reporte fue enviado al administrador.")
            return redirect("core:panel")
    else:
        form = ReporteProblemaForm()

    return render(request, "core/reportar_problema.html", {"form": form})


@admin_requerido
def lista_reportes(request):
    reportes = ReporteProblema.objects.select_related("reportado_por").all()
    contexto = {"reportes": reportes, "estados": ReporteProblema.Estado.choices}
    return render(request, "core/lista_reportes.html", contexto)


@admin_requerido
def cambiar_estado_reporte(request, pk):
    reporte = get_object_or_404(ReporteProblema, pk=pk)
    if request.method == "POST":
        nuevo_estado = request.POST.get("estado")
        if nuevo_estado in ReporteProblema.Estado.values:
            reporte.estado = nuevo_estado
            reporte.resuelto_en = timezone.now() if nuevo_estado == ReporteProblema.Estado.RESUELTO else None
            reporte.save()
            messages.success(request, "Reporte actualizado.")
    return redirect("core:lista_reportes")
