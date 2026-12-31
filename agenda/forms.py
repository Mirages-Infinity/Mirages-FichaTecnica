from datetime import datetime, timedelta

from django import forms
from django.forms import modelformset_factory

from accounts.models import Usuario
from pacientes.models import Paciente

from .models import (
    HORARIO_GLOBAL_FIN,
    HORARIO_GLOBAL_INICIO,
    BloqueoHorario,
    Cita,
    Destinatario,
    HorarioProfesional,
    horario_de,
)

CAMPO_CLASES = "input-field"
DURACION_SESION = timedelta(hours=1)
FORMATOS_HORA = ["%H:%M", "%H:%M:%S"]


def horas_disponibles():
    """Horas en punto entre el horario global de atención (p.ej. 08:00 a 16:00)."""
    horas = []
    hora = HORARIO_GLOBAL_INICIO.hour
    while hora < HORARIO_GLOBAL_FIN.hour:
        etiqueta = f"{hora:02d}:00"
        horas.append((etiqueta, etiqueta))
        hora += 1
    return horas


class CitaForm(forms.ModelForm):
    pacientes = forms.ModelMultipleChoiceField(
        queryset=Paciente.objects.filter(activo=True),
        widget=forms.CheckboxSelectMultiple,
        label="Paciente(s)",
        help_text="Selecciona uno para una sesión individual, o varios para una sesión grupal.",
    )
    profesionales = forms.ModelMultipleChoiceField(
        queryset=Usuario.objects.filter(rol=Usuario.Rol.MEDICO, is_active=True),
        widget=forms.CheckboxSelectMultiple,
        help_text="Selecciona uno o dos profesionales (sesión dupla / conjunta).",
    )
    fecha = forms.DateField(
        widget=forms.DateInput(attrs={"class": CAMPO_CLASES, "type": "date"}, format="%Y-%m-%d"),
        input_formats=["%Y-%m-%d"],
    )
    hora_inicio = forms.ChoiceField(
        choices=horas_disponibles,
        label="Hora inicio",
        widget=forms.Select(attrs={"class": CAMPO_CLASES}),
        help_text="La sesión dura 1 hora automáticamente.",
    )
    destinatario = forms.ChoiceField(
        choices=Destinatario.choices,
        initial=Destinatario.NINO,
        label="Esta sesión es para",
        widget=forms.RadioSelect,
    )

    class Meta:
        model = Cita
        fields = ["pacientes", "profesionales", "fecha", "hora_inicio", "sala", "lugar", "notas"]
        widgets = {
            "sala": forms.Select(attrs={"class": CAMPO_CLASES}),
            "lugar": forms.Select(attrs={"class": CAMPO_CLASES}),
            "notas": forms.TextInput(attrs={"class": CAMPO_CLASES, "placeholder": "Notas breves (opcional)"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            if self.instance.hora_inicio:
                self.initial["hora_inicio"] = self.instance.hora_inicio.strftime("%H:%M")
            primera_asistencia = self.instance.asistencias.first()
            if primera_asistencia:
                self.fields["destinatario"].initial = primera_asistencia.destinatario

    def clean_hora_inicio(self):
        valor = self.cleaned_data["hora_inicio"]
        return datetime.strptime(valor, "%H:%M").time()

    def clean(self):
        cleaned = super().clean()
        fecha = cleaned.get("fecha")
        hora_inicio = cleaned.get("hora_inicio")
        sala = cleaned.get("sala")
        profesionales = cleaned.get("profesionales")

        if not (fecha and hora_inicio):
            return cleaned

        hora_fin = (datetime.combine(fecha, hora_inicio) + DURACION_SESION).time()
        cleaned["hora_fin"] = hora_fin

        if sala:
            otras_en_sala = Cita.objects.filter(fecha=fecha, sala=sala).exclude(pk=self.instance.pk)
            for otra in otras_en_sala:
                if hora_inicio < otra.hora_fin and hora_fin > otra.hora_inicio:
                    raise forms.ValidationError(
                        f"La sala {otra.get_sala_display()} ya está ocupada ese día de "
                        f"{otra.hora_inicio.strftime('%H:%M')} a {otra.hora_fin.strftime('%H:%M')}."
                    )

        for profesional in profesionales or []:
            nombre = profesional.get_full_name() or profesional.username
            dia_semana = fecha.weekday()
            inicio_horario, fin_horario = horario_de(profesional, dia_semana)
            if not (inicio_horario <= hora_inicio and hora_fin <= fin_horario):
                raise forms.ValidationError(
                    f"{nombre} no atiende en ese horario (su horario ese día es "
                    f"{inicio_horario.strftime('%H:%M')} a {fin_horario.strftime('%H:%M')})."
                )

            bloqueos = BloqueoHorario.objects.filter(profesional=profesional, fecha=fecha).exclude(
                hora_fin__lte=hora_inicio
            ).exclude(hora_inicio__gte=hora_fin)
            if bloqueos.exists():
                raise forms.ValidationError(f"{nombre} tiene un bloqueo de horario administrativo a esa hora.")

            otras_del_profesional = Cita.objects.filter(fecha=fecha, profesionales=profesional).exclude(
                pk=self.instance.pk
            )
            for otra in otras_del_profesional:
                if hora_inicio < otra.hora_fin and hora_fin > otra.hora_inicio:
                    raise forms.ValidationError(f"{nombre} ya tiene otra cita agendada a esa hora.")

        return cleaned

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.hora_fin = self.cleaned_data["hora_fin"]
        if commit:
            instance.save()
            self.save_m2m()
        return instance


class HorarioForm(forms.ModelForm):
    hora_inicio = forms.TimeField(
        widget=forms.TimeInput(attrs={"class": CAMPO_CLASES, "type": "time"}, format="%H:%M"),
        input_formats=FORMATOS_HORA,
    )
    hora_fin = forms.TimeField(
        widget=forms.TimeInput(attrs={"class": CAMPO_CLASES, "type": "time"}, format="%H:%M"),
        input_formats=FORMATOS_HORA,
    )

    class Meta:
        model = HorarioProfesional
        fields = ["hora_inicio", "hora_fin"]

    def clean(self):
        cleaned = super().clean()
        inicio, fin = cleaned.get("hora_inicio"), cleaned.get("hora_fin")
        if inicio and fin and fin <= inicio:
            raise forms.ValidationError("La hora de término debe ser posterior a la de inicio.")
        return cleaned


HorarioFormSet = modelformset_factory(HorarioProfesional, form=HorarioForm, extra=0)


class BloqueoHorarioForm(forms.ModelForm):
    fecha = forms.DateField(
        widget=forms.DateInput(attrs={"class": CAMPO_CLASES, "type": "date"}, format="%Y-%m-%d"),
        input_formats=["%Y-%m-%d"],
    )
    hora_inicio = forms.TimeField(
        widget=forms.TimeInput(attrs={"class": CAMPO_CLASES, "type": "time"}, format="%H:%M"),
        input_formats=FORMATOS_HORA,
    )
    hora_fin = forms.TimeField(
        widget=forms.TimeInput(attrs={"class": CAMPO_CLASES, "type": "time"}, format="%H:%M"),
        input_formats=FORMATOS_HORA,
    )

    class Meta:
        model = BloqueoHorario
        fields = ["fecha", "hora_inicio", "hora_fin", "motivo"]
        widgets = {
            "motivo": forms.TextInput(attrs={"class": CAMPO_CLASES, "placeholder": "Motivo (opcional)"}),
        }

    def clean(self):
        cleaned = super().clean()
        inicio, fin = cleaned.get("hora_inicio"), cleaned.get("hora_fin")
        if inicio and fin and fin <= inicio:
            raise forms.ValidationError("La hora de término debe ser posterior a la de inicio.")
        return cleaned
