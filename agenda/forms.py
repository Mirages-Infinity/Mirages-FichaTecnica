from django import forms

from accounts.models import Usuario
from pacientes.models import Paciente

from .models import Cita

CAMPO_CLASES = "input-field"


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
    hora_inicio = forms.TimeField(
        widget=forms.TimeInput(attrs={"class": CAMPO_CLASES, "type": "time"}, format="%H:%M"),
        input_formats=["%H:%M", "%H:%M:%S"],
    )
    hora_fin = forms.TimeField(
        widget=forms.TimeInput(attrs={"class": CAMPO_CLASES, "type": "time"}, format="%H:%M"),
        input_formats=["%H:%M", "%H:%M:%S"],
    )

    class Meta:
        model = Cita
        fields = ["pacientes", "profesionales", "fecha", "hora_inicio", "hora_fin", "lugar", "notas"]
        widgets = {
            "lugar": forms.Select(attrs={"class": CAMPO_CLASES}),
            "notas": forms.TextInput(attrs={"class": CAMPO_CLASES, "placeholder": "Notas breves (opcional)"}),
        }

    def clean(self):
        cleaned = super().clean()
        inicio, fin = cleaned.get("hora_inicio"), cleaned.get("hora_fin")
        if inicio and fin and fin <= inicio:
            raise forms.ValidationError("La hora de término debe ser posterior a la hora de inicio.")
        return cleaned
