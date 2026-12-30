from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import admin_requerido, personal_requerido, puede_agregar_pacientes_requerido
from accounts.models import Usuario
from agenda.models import AsistenciaCita, Destinatario, EstadoAsistencia
from evoluciones.models import Evolucion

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

    grado_tea = request.GET.get("grado_tea", "")
    if grado_tea:
        pacientes = pacientes.filter(grado_tea=grado_tea)

    contexto = {
        "pacientes": pacientes,
        "busqueda": busqueda,
        "estado": estado,
        "estados": Paciente.Estado.choices,
        "grado_tea": grado_tea,
        "grados_tea": Paciente.GradoTEA.choices,
    }
    return render(request, "pacientes/lista.html", contexto)


@puede_agregar_pacientes_requerido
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
    asistencias_totales = (
        AsistenciaCita.objects.filter(paciente=paciente)
        .select_related("cita")
        .prefetch_related("cita__profesionales", "cita__pacientes")
        .order_by("-cita__fecha", "-cita__hora_inicio")
    )

    total_sesiones_agendadas = asistencias_totales.count()
    ocurridas = asistencias_totales.exclude(estado_asistencia=EstadoAsistencia.PENDIENTE).count()
    asistidas = asistencias_totales.filter(estado_asistencia=EstadoAsistencia.ASISTIO).count()
    porcentaje_asistencia = round((asistidas / ocurridas) * 100, 1) if ocurridas else None

    filtro_profesional = request.GET.get("profesional", "")
    filtro_destinatario = request.GET.get("destinatario", "")

    asistencias = asistencias_totales
    evoluciones = paciente.evoluciones.select_related().prefetch_related("profesionales", "adjuntos").all()
    if filtro_profesional:
        asistencias = asistencias.filter(cita__profesionales=filtro_profesional)
        evoluciones = evoluciones.filter(profesionales=filtro_profesional)
    if filtro_destinatario:
        asistencias = asistencias.filter(destinatario=filtro_destinatario)
        evoluciones = evoluciones.filter(destinatario=filtro_destinatario)

    asistencias = list(asistencias.distinct()[:20])
    for asistencia in asistencias:
        asistencia.tiene_evolucion = asistencia.cita.tiene_evolucion_de(paciente)

    contexto = {
        "paciente": paciente,
        "asistencias": asistencias,
        "evoluciones": evoluciones.distinct(),
        "total_sesiones_agendadas": total_sesiones_agendadas,
        "asistidas": asistidas,
        "porcentaje_asistencia": porcentaje_asistencia,
        "filtro_profesional": filtro_profesional,
        "filtro_destinatario": filtro_destinatario,
        "profesionales": Usuario.objects.filter(rol=Usuario.Rol.MEDICO, is_active=True).order_by("first_name"),
        "destinatarios": Destinatario.choices,
    }
    return render(request, "pacientes/detalle.html", contexto)


@personal_requerido
def lista_cuidadores(request):
    pacientes_ids = set(
        AsistenciaCita.objects.filter(destinatario=Destinatario.CUIDADOR).values_list("paciente_id", flat=True)
    ) | set(
        Evolucion.objects.filter(destinatario=Destinatario.CUIDADOR).values_list("paciente_id", flat=True)
    )
    cuidadores = Paciente.objects.filter(pk__in=pacientes_ids).order_by("nombre_cuidador")

    busqueda = request.GET.get("q", "").strip()
    if busqueda:
        cuidadores = cuidadores.filter(
            Q(nombre_cuidador__icontains=busqueda) | Q(rut_cuidador__icontains=busqueda)
        )

    contexto = {"cuidadores": cuidadores, "busqueda": busqueda}
    return render(request, "pacientes/lista_cuidadores.html", contexto)


@personal_requerido
def detalle_cuidador(request, pk):
    paciente = get_object_or_404(Paciente, pk=pk)
    asistencias = (
        AsistenciaCita.objects.filter(paciente=paciente, destinatario=Destinatario.CUIDADOR)
        .select_related("cita")
        .prefetch_related("cita__profesionales")
        .order_by("-cita__fecha", "-cita__hora_inicio")
    )
    evoluciones = (
        Evolucion.objects.filter(paciente=paciente, destinatario=Destinatario.CUIDADOR)
        .prefetch_related("profesionales", "adjuntos")
    )
    contexto = {
        "paciente": paciente,
        "asistencias": asistencias,
        "evoluciones": evoluciones,
    }
    return render(request, "pacientes/detalle_cuidador.html", contexto)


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
