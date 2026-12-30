from django.conf import settings
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import personal_requerido
from accounts.utils import colores_por_profesional
from agenda.models import AsistenciaCita, Cita, EstadoAsistencia
from pacientes.models import Paciente

from .forms import AdjuntoForm, EvolucionForm
from .models import Adjunto, Evolucion


@personal_requerido
def crear_evolucion(request, paciente_pk):
    paciente = get_object_or_404(Paciente, pk=paciente_pk)
    cita_id = request.GET.get("cita")
    cita = Cita.objects.filter(pk=cita_id).first() if cita_id else None

    if request.method == "POST":
        form = EvolucionForm(request.POST)
        archivos_form = AdjuntoForm(request.POST, request.FILES)
        if form.is_valid() and archivos_form.is_valid():
            evolucion = form.save(commit=False)
            evolucion.paciente = paciente
            evolucion.cita = cita
            evolucion.registrado_por = request.user
            evolucion.save()
            form.save_m2m()

            for archivo in request.FILES.getlist("archivos"):
                if archivo.size > settings.MAX_UPLOAD_SIZE:
                    messages.warning(request, f"'{archivo.name}' supera el tamaño máximo permitido (10 MB) y no se adjuntó.")
                    continue
                Adjunto.objects.create(evolucion=evolucion, archivo=archivo, subido_por=request.user)

            if cita:
                AsistenciaCita.objects.filter(cita=cita, paciente=paciente).update(
                    estado_asistencia=EstadoAsistencia.ASISTIO
                )

            messages.success(request, "Ficha de evolución registrada correctamente.")
            return redirect("pacientes:detalle", pk=paciente.pk)
    else:
        inicial = {}
        if cita:
            inicial = {
                "profesionales": cita.profesionales.all(),
                "fecha_atencion": cita.fecha,
                "hora_atencion": cita.hora_inicio,
            }
            asistencia = cita.asistencia_de(paciente)
            if asistencia:
                inicial["destinatario"] = asistencia.destinatario
        form = EvolucionForm(initial=inicial)
        archivos_form = AdjuntoForm()

    contexto = {
        "form": form,
        "archivos_form": archivos_form,
        "paciente": paciente,
        "cita": cita,
        "modo": "crear",
        "colores_profesionales": colores_por_profesional(),
    }
    return render(request, "evoluciones/form.html", contexto)


@personal_requerido
def editar_evolucion(request, pk):
    evolucion = get_object_or_404(Evolucion, pk=pk)
    if not (request.user.es_admin or evolucion.registrado_por_id == request.user.pk):
        messages.error(request, "Solo quien registró esta ficha de evolución (o un administrador) puede editarla.")
        return redirect("pacientes:detalle", pk=evolucion.paciente.pk)
    if request.method == "POST":
        form = EvolucionForm(request.POST, instance=evolucion)
        archivos_form = AdjuntoForm(request.POST, request.FILES)
        if form.is_valid() and archivos_form.is_valid():
            form.save()
            for archivo in request.FILES.getlist("archivos"):
                if archivo.size > settings.MAX_UPLOAD_SIZE:
                    messages.warning(request, f"'{archivo.name}' supera el tamaño máximo permitido (10 MB) y no se adjuntó.")
                    continue
                Adjunto.objects.create(evolucion=evolucion, archivo=archivo, subido_por=request.user)
            messages.success(request, "Ficha de evolución actualizada.")
            return redirect("pacientes:detalle", pk=evolucion.paciente.pk)
    else:
        form = EvolucionForm(instance=evolucion)
        archivos_form = AdjuntoForm()

    contexto = {
        "form": form,
        "archivos_form": archivos_form,
        "paciente": evolucion.paciente,
        "evolucion": evolucion,
        "modo": "editar",
        "colores_profesionales": colores_por_profesional(),
    }
    return render(request, "evoluciones/form.html", contexto)


@personal_requerido
def eliminar_adjunto(request, pk):
    adjunto = get_object_or_404(Adjunto, pk=pk)
    paciente_pk = adjunto.evolucion.paciente.pk
    adjunto.archivo.delete(save=False)
    adjunto.delete()
    messages.success(request, "Archivo adjunto eliminado.")
    return redirect("pacientes:detalle", pk=paciente_pk)
