from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import admin_requerido, personal_requerido
from agenda.models import AsistenciaCita, EstadoAsistencia

from .forms import DiagnosticoForm, PacienteForm
from .models import Diagnostico, Paciente


@personal_requerido
def lista_pacientes(request):
    pacientes = Paciente.objects.filter(activo=True).prefetch_related("diagnosticos")

    busqueda = request.GET.get("q", "").strip()
    if busqueda:
        pacientes = pacientes.filter(Q(nombre_completo__icontains=busqueda) | Q(rut__icontains=busqueda))

    estado = request.GET.get("estado", "")
    if estado:
        pacientes = pacientes.filter(estado=estado)

    contexto = {
        "pacientes": pacientes,
        "busqueda": busqueda,
        "estado": estado,
        "estados": Paciente.Estado.choices,
    }
    return render(request, "pacientes/lista.html", contexto)


@personal_requerido
def crear_paciente(request):
    if request.method == "POST":
        form = PacienteForm(request.POST)
        if form.is_valid():
            paciente = form.save(commit=False)
            paciente.creado_por = request.user
            paciente.save()
            form.save_m2m()
            messages.success(request, "Paciente registrado correctamente.")
            return redirect("pacientes:detalle", pk=paciente.pk)
    else:
        form = PacienteForm()
    return render(request, "pacientes/form.html", {"form": form, "modo": "crear"})


@personal_requerido
def editar_paciente(request, pk):
    paciente = get_object_or_404(Paciente, pk=pk)
    if request.method == "POST":
        form = PacienteForm(request.POST, instance=paciente)
        if form.is_valid():
            form.save()
            messages.success(request, "Ficha del paciente actualizada.")
            return redirect("pacientes:detalle", pk=paciente.pk)
    else:
        form = PacienteForm(instance=paciente)
    return render(request, "pacientes/form.html", {"form": form, "modo": "editar", "paciente": paciente})


@personal_requerido
def detalle_paciente(request, pk):
    paciente = get_object_or_404(Paciente, pk=pk)
    asistencias = (
        AsistenciaCita.objects.filter(paciente=paciente)
        .select_related("cita")
        .prefetch_related("cita__profesionales", "cita__pacientes")
        .order_by("-cita__fecha", "-cita__hora_inicio")
    )
    evoluciones = paciente.evoluciones.select_related().prefetch_related("profesionales", "adjuntos").all()

    total_citas = asistencias.exclude(estado_asistencia=EstadoAsistencia.PENDIENTE).count()
    asistidas = asistencias.filter(estado_asistencia=EstadoAsistencia.ASISTIO).count()
    porcentaje_asistencia = round((asistidas / total_citas) * 100, 1) if total_citas else None

    asistencias = list(asistencias[:20])
    for asistencia in asistencias:
        asistencia.tiene_evolucion = asistencia.cita.tiene_evolucion_de(paciente)

    contexto = {
        "paciente": paciente,
        "asistencias": asistencias,
        "evoluciones": evoluciones,
        "total_citas": total_citas,
        "asistidas": asistidas,
        "porcentaje_asistencia": porcentaje_asistencia,
    }
    return render(request, "pacientes/detalle.html", contexto)


@admin_requerido
def alternar_estado_paciente(request, pk):
    paciente = get_object_or_404(Paciente, pk=pk)
    paciente.activo = not paciente.activo
    paciente.save(update_fields=["activo"])
    estado = "activado" if paciente.activo else "dado de baja"
    messages.success(request, f"Paciente {estado} correctamente.")
    return redirect("pacientes:lista")


@admin_requerido
@require_POST
def eliminar_paciente(request, pk):
    paciente = get_object_or_404(Paciente, pk=pk)
    for evolucion in paciente.evoluciones.all():
        for adjunto in evolucion.adjuntos.all():
            adjunto.archivo.delete(save=False)
    nombre = paciente.nombre_completo
    paciente.delete()
    messages.success(request, f"Paciente {nombre} eliminado permanentemente, junto con su historial.")
    return redirect("pacientes:lista")


@admin_requerido
def gestion_diagnosticos(request):
    diagnosticos = Diagnostico.objects.annotate(total_pacientes=Count("pacientes"))
    if request.method == "POST":
        form = DiagnosticoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Diagnóstico agregado al catálogo.")
            return redirect("pacientes:diagnosticos")
    else:
        form = DiagnosticoForm()
    return render(request, "pacientes/diagnosticos.html", {"diagnosticos": diagnosticos, "form": form})


@admin_requerido
def eliminar_diagnostico(request, pk):
    diagnostico = get_object_or_404(Diagnostico, pk=pk)
    diagnostico.delete()
    messages.success(request, "Diagnóstico eliminado del catálogo.")
    return redirect("pacientes:diagnosticos")
