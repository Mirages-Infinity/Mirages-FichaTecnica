from datetime import date

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from accounts.decorators import personal_requerido
from accounts.models import Usuario
from accounts.utils import colores_por_profesional

from .forms import BloqueoHorarioForm, CitaForm, HorarioFormSet
from .models import AsistenciaCita, BloqueoHorario, Cita, EstadoAsistencia, HorarioProfesional


@personal_requerido
def calendario(request):
    profesionales = Usuario.objects.filter(rol=Usuario.Rol.MEDICO, is_active=True).order_by("first_name")
    profesional_seleccionado = request.GET.get("profesional")
    if profesional_seleccionado is None and request.user.es_medico:
        # Al entrar por primera vez, cada médico ve su propia agenda (puede cambiar el filtro libremente).
        profesional_seleccionado = str(request.user.pk)
    contexto = {
        "profesionales": profesionales,
        "profesional_seleccionado": profesional_seleccionado or "",
    }
    return render(request, "agenda/calendario.html", contexto)


@personal_requerido
def eventos_json(request):
    citas = Cita.objects.prefetch_related(
        "pacientes", "profesionales", "profesionales__especialidad", "asistencias"
    )

    inicio = request.GET.get("start")
    fin = request.GET.get("end")
    if inicio:
        citas = citas.filter(fecha__gte=inicio[:10])
    if fin:
        citas = citas.filter(fecha__lte=fin[:10])

    profesional_id = request.GET.get("profesional")
    if profesional_id:
        citas = citas.filter(profesionales__id=profesional_id)

    eventos = []
    for cita in citas.distinct():
        profesionales = list(cita.profesionales.all())
        colores = []
        for p in profesionales:
            if p.especialidad and p.especialidad.hex_color not in colores:
                colores.append(p.especialidad.hex_color)
        if not colores:
            colores = ["#145785"]

        nombres_profesionales = ", ".join(p.get_full_name() or p.username for p in profesionales)
        asistencias = {a.paciente_id: a for a in cita.asistencias.all()}
        pacientes_info = []
        for paciente in cita.pacientes.all():
            asistencia = asistencias.get(paciente.id)
            pacientes_info.append(
                {
                    "id": paciente.id,
                    "nombre": paciente.nombre_completo,
                    "estado": asistencia.get_estado_asistencia_display() if asistencia else "Pendiente",
                    "estadoCodigo": asistencia.estado_asistencia if asistencia else EstadoAsistencia.PENDIENTE,
                    "confirmado": asistencia.confirmado_por_cuidador if asistencia else False,
                }
            )

        es_grupal = len(pacientes_info) > 1
        if not pacientes_info:
            titulo = "(sin pacientes)"
        elif es_grupal:
            titulo = f"Grupal ({len(pacientes_info)} niños)"
        else:
            titulo = pacientes_info[0]["nombre"]

        eventos.append(
            {
                "id": cita.id,
                "title": titulo,
                "start": f"{cita.fecha}T{cita.hora_inicio}",
                "end": f"{cita.fecha}T{cita.hora_fin}",
                "url": f"/agenda/citas/{cita.id}/editar/",
                "extendedProps": {
                    "pacientes": pacientes_info,
                    "esGrupal": es_grupal,
                    "profesionales": nombres_profesionales,
                    "lugar": cita.get_lugar_display(),
                    "sala": cita.get_sala_display(),
                    "esDupla": len(colores) > 1,
                    "colores": colores,
                },
            }
        )
    return JsonResponse(eventos, safe=False)


def _aplicar_destinatario(cita, destinatario):
    AsistenciaCita.objects.filter(cita=cita).update(destinatario=destinatario)


@personal_requerido
def crear_cita(request):
    fecha_inicial = request.GET.get("fecha", "")
    paciente_inicial = request.GET.get("paciente", "")
    if request.method == "POST":
        form = CitaForm(request.POST)
        if form.is_valid():
            cita = form.save(commit=False)
            cita.creado_por = request.user
            cita.save()
            form.save_m2m()
            _aplicar_destinatario(cita, form.cleaned_data["destinatario"])
            messages.success(request, "Cita agendada correctamente.")
            return redirect("agenda:calendario")
    else:
        inicial = {}
        if fecha_inicial:
            inicial["fecha"] = fecha_inicial
        if paciente_inicial:
            inicial["pacientes"] = [paciente_inicial]
        form = CitaForm(initial=inicial)
    contexto = {"form": form, "modo": "crear", "colores_profesionales": colores_por_profesional()}
    return render(request, "agenda/form_cita.html", contexto)


@personal_requerido
def editar_cita(request, pk):
    cita = get_object_or_404(Cita, pk=pk)
    if request.method == "POST":
        form = CitaForm(request.POST, instance=cita)
        if form.is_valid():
            form.save()
            _aplicar_destinatario(cita, form.cleaned_data["destinatario"])
            messages.success(request, "Cita actualizada correctamente.")
            return redirect("agenda:calendario")
    else:
        form = CitaForm(instance=cita)
    contexto = {"form": form, "modo": "editar", "cita": cita, "colores_profesionales": colores_por_profesional()}
    return render(request, "agenda/form_cita.html", contexto)


@personal_requerido
@require_POST
def eliminar_cita(request, pk):
    cita = get_object_or_404(Cita, pk=pk)
    cita.delete()
    messages.success(request, "Cita eliminada.")
    return redirect("agenda:calendario")


@personal_requerido
@require_POST
def cambiar_estado_asistencia(request, pk):
    estado = request.POST.get("estado")
    paciente_id = request.POST.get("paciente_id")
    if estado not in dict(EstadoAsistencia.choices):
        return JsonResponse({"ok": False, "error": "Estado inválido"}, status=400)
    asistencia = get_object_or_404(AsistenciaCita, cita_id=pk, paciente_id=paciente_id)
    asistencia.estado_asistencia = estado
    asistencia.save(update_fields=["estado_asistencia"])
    respuesta = {
        "ok": True,
        "estado": asistencia.get_estado_asistencia_display(),
        "pacienteId": asistencia.paciente_id,
    }
    if estado == EstadoAsistencia.REPROGRAMADA:
        respuesta["reprogramarUrl"] = f"/agenda/citas/nueva/?paciente={asistencia.paciente_id}"
    return JsonResponse(respuesta)


@personal_requerido
def mi_horario(request):
    profesional = request.user
    profesional_id = request.GET.get("profesional")
    if profesional_id and request.user.es_admin:
        profesional = get_object_or_404(Usuario, pk=profesional_id, rol=Usuario.Rol.MEDICO)
    elif not request.user.es_medico:
        profesionales = Usuario.objects.filter(rol=Usuario.Rol.MEDICO, is_active=True).order_by("first_name")
        if not profesionales.exists():
            messages.error(request, "No hay profesionales registrados.")
            return redirect("core:panel")
        profesional = profesionales.first()

    for dia in HorarioProfesional.Dia.values:
        HorarioProfesional.objects.get_or_create(profesional=profesional, dia_semana=dia)

    queryset = HorarioProfesional.objects.filter(profesional=profesional).order_by("dia_semana")

    if request.method == "POST" and "guardar_horario" in request.POST:
        formset = HorarioFormSet(request.POST, queryset=queryset, prefix="horario")
        if formset.is_valid():
            formset.save()
            messages.success(request, "Horario de atención actualizado.")
            return redirect(f"{request.path}?profesional={profesional.pk}")
    else:
        formset = HorarioFormSet(queryset=queryset, prefix="horario")

    if request.method == "POST" and "agregar_bloqueo" in request.POST:
        bloqueo_form = BloqueoHorarioForm(request.POST)
        if bloqueo_form.is_valid():
            bloqueo = bloqueo_form.save(commit=False)
            bloqueo.profesional = profesional
            bloqueo.save()
            messages.success(request, "Bloqueo de horario agregado.")
            return redirect(f"{request.path}?profesional={profesional.pk}")
    else:
        bloqueo_form = BloqueoHorarioForm()

    contexto = {
        "profesional": profesional,
        "profesionales": Usuario.objects.filter(rol=Usuario.Rol.MEDICO, is_active=True).order_by("first_name"),
        "dias": HorarioProfesional.Dia.choices,
        "formset": formset,
        "bloqueo_form": bloqueo_form,
        "bloqueos": BloqueoHorario.objects.filter(profesional=profesional, fecha__gte=date.today()),
    }
    return render(request, "agenda/mi_horario.html", contexto)


@personal_requerido
@require_POST
def eliminar_bloqueo(request, pk):
    bloqueo = get_object_or_404(BloqueoHorario, pk=pk)
    if not (request.user.es_admin or bloqueo.profesional_id == request.user.pk):
        messages.error(request, "No tienes permiso para eliminar ese bloqueo.")
        return redirect("agenda:mi_horario")
    profesional_id = bloqueo.profesional_id
    bloqueo.delete()
    messages.success(request, "Bloqueo eliminado.")
    return redirect(f"{reverse('agenda:mi_horario')}?profesional={profesional_id}")


@personal_requerido
def reportes(request):
    hoy = date.today()
    try:
        anio = int(request.GET.get("anio", hoy.year))
        mes = int(request.GET.get("mes", hoy.month))
    except ValueError:
        anio, mes = hoy.year, hoy.month

    asistencias_mes = AsistenciaCita.objects.filter(
        cita__fecha__year=anio, cita__fecha__month=mes
    ).select_related("paciente").prefetch_related("cita__profesionales")

    total_global = asistencias_mes.exclude(estado_asistencia=EstadoAsistencia.PENDIENTE).count()
    asistidas_global = asistencias_mes.filter(estado_asistencia=EstadoAsistencia.ASISTIO).count()
    porcentaje_global = round((asistidas_global / total_global) * 100, 1) if total_global else None

    por_paciente = {}
    por_profesional = {}
    for asistencia in asistencias_mes:
        if asistencia.estado_asistencia == EstadoAsistencia.PENDIENTE:
            continue
        datos = por_paciente.setdefault(
            asistencia.paciente_id, {"nombre": asistencia.paciente.nombre_completo, "total": 0, "asistidas": 0}
        )
        datos["total"] += 1
        if asistencia.estado_asistencia == EstadoAsistencia.ASISTIO:
            datos["asistidas"] += 1
            for prof in asistencia.cita.profesionales.all():
                nombre = prof.get_full_name() or prof.username
                por_profesional[nombre] = por_profesional.get(nombre, 0) + 1

    reporte_pacientes = [
        {
            "paciente_id": paciente_id,
            "paciente": d["nombre"],
            "total": d["total"],
            "asistidas": d["asistidas"],
            "porcentaje": round((d["asistidas"] / d["total"]) * 100, 1) if d["total"] else 0,
        }
        for paciente_id, d in sorted(por_paciente.items(), key=lambda item: item[1]["nombre"])
    ]

    reporte_profesionales = sorted(por_profesional.items())

    contexto = {
        "anio": anio,
        "mes": mes,
        "total_global": total_global,
        "asistidas_global": asistidas_global,
        "porcentaje_global": porcentaje_global,
        "reporte_pacientes": reporte_pacientes,
        "reporte_profesionales": reporte_profesionales,
        "meses": [
            (1, "Enero"), (2, "Febrero"), (3, "Marzo"), (4, "Abril"), (5, "Mayo"), (6, "Junio"),
            (7, "Julio"), (8, "Agosto"), (9, "Septiembre"), (10, "Octubre"), (11, "Noviembre"), (12, "Diciembre"),
        ],
    }
    return render(request, "agenda/reportes.html", contexto)
