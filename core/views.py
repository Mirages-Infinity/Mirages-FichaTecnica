from datetime import date, timedelta

from django.shortcuts import render

from accounts.decorators import personal_requerido
from accounts.models import Usuario
from agenda.models import Cita
from pacientes.models import Paciente


@personal_requerido
def panel(request):
    usuario = request.user
    hoy = date.today()
    en_7_dias = hoy + timedelta(days=7)

    citas_hoy = Cita.objects.filter(fecha=hoy).select_related("paciente").prefetch_related("profesionales")
    if usuario.es_medico:
        citas_hoy = citas_hoy.filter(profesionales=usuario)

    proximas_citas = (
        Cita.objects.filter(fecha__gt=hoy, fecha__lte=en_7_dias)
        .select_related("paciente")
        .prefetch_related("profesionales")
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
