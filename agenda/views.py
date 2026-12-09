from datetime import date

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import personal_requerido
from accounts.models import Usuario
from accounts.utils import colores_por_profesional

from .forms import CitaForm
from .models import Cita


@personal_requerido
def calendario(request):
    profesionales = Usuario.objects.filter(rol=Usuario.Rol.MEDICO, is_active=True).order_by("first_name")
    contexto = {
        "profesionales": profesionales,
        "profesional_seleccionado": request.GET.get("profesional", ""),
    }
    return render(request, "agenda/calendario.html", contexto)


@personal_requerido
def eventos_json(request):
    citas = Cita.objects.select_related("paciente").prefetch_related(
        "profesionales", "profesionales__especialidad"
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
    for cita in citas:
        profesionales = list(cita.profesionales.all())
        colores = []
        for p in profesionales:
            if p.especialidad and p.especialidad.hex_color not in colores:
                colores.append(p.especialidad.hex_color)
        if not colores:
            colores = ["#145785"]

        nombres_profesionales = ", ".join(p.get_full_name() or p.username for p in profesionales)

        eventos.append(
            {
                "id": cita.id,
                "title": f"{cita.paciente.nombre_completo}",
                "start": f"{cita.fecha}T{cita.hora_inicio}",
                "end": f"{cita.fecha}T{cita.hora_fin}",
                "url": f"/agenda/citas/{cita.id}/editar/",
                "extendedProps": {
                    "pacienteId": cita.paciente_id,
                    "paciente": cita.paciente.nombre_completo,
                    "profesionales": nombres_profesionales,
                    "estado": cita.get_estado_asistencia_display(),
                    "estadoCodigo": cita.estado_asistencia,
                    "lugar": cita.get_lugar_display(),
                    "esDupla": len(colores) > 1,
                    "colores": colores,
                    "confirmado": cita.confirmado_por_cuidador,
                },
            }
        )
    return JsonResponse(eventos, safe=False)


@personal_requerido
def crear_cita(request):
    fecha_inicial = request.GET.get("fecha", "")
    if request.method == "POST":
        form = CitaForm(request.POST)
        if form.is_valid():
            cita = form.save(commit=False)
            cita.creado_por = request.user
            cita.save()
            form.save_m2m()
            messages.success(request, "Cita agendada correctamente.")
            return redirect("agenda:calendario")
    else:
        inicial = {"fecha": fecha_inicial} if fecha_inicial else {}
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
    cita = get_object_or_404(Cita, pk=pk)
    estado = request.POST.get("estado")
    if estado in dict(Cita.EstadoAsistencia.choices):
        cita.estado_asistencia = estado
        cita.save(update_fields=["estado_asistencia"])
        return JsonResponse({"ok": True, "estado": cita.get_estado_asistencia_display()})
    return JsonResponse({"ok": False, "error": "Estado inválido"}, status=400)


@personal_requerido
def reportes(request):
    hoy = date.today()
    try:
        anio = int(request.GET.get("anio", hoy.year))
        mes = int(request.GET.get("mes", hoy.month))
    except ValueError:
        anio, mes = hoy.year, hoy.month

    citas_mes = Cita.objects.filter(fecha__year=anio, fecha__month=mes)
    total_global = citas_mes.exclude(estado_asistencia=Cita.EstadoAsistencia.PENDIENTE).count()
    asistidas_global = citas_mes.filter(estado_asistencia=Cita.EstadoAsistencia.ASISTIO).count()
    porcentaje_global = round((asistidas_global / total_global) * 100, 1) if total_global else None

    por_paciente = {}
    for cita in citas_mes.select_related("paciente"):
        if cita.estado_asistencia == Cita.EstadoAsistencia.PENDIENTE:
            continue
        datos = por_paciente.setdefault(
            cita.paciente.nombre_completo, {"total": 0, "asistidas": 0}
        )
        datos["total"] += 1
        if cita.estado_asistencia == Cita.EstadoAsistencia.ASISTIO:
            datos["asistidas"] += 1

    reporte_pacientes = [
        {
            "paciente": nombre,
            "total": d["total"],
            "asistidas": d["asistidas"],
            "porcentaje": round((d["asistidas"] / d["total"]) * 100, 1) if d["total"] else 0,
        }
        for nombre, d in sorted(por_paciente.items())
    ]

    por_profesional = {}
    for cita in citas_mes.filter(estado_asistencia=Cita.EstadoAsistencia.ASISTIO).prefetch_related("profesionales"):
        for prof in cita.profesionales.all():
            nombre = prof.get_full_name() or prof.username
            por_profesional[nombre] = por_profesional.get(nombre, 0) + 1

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
