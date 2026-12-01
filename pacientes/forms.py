from django import forms

from .models import Diagnostico, Paciente

CAMPO_CLASES = "input-field"


class PacienteForm(forms.ModelForm):
    fecha_nacimiento = forms.DateField(
        widget=forms.DateInput(attrs={"class": CAMPO_CLASES, "type": "date"}, format="%Y-%m-%d"),
        input_formats=["%Y-%m-%d"],
        label="Fecha de nacimiento",
    )

    class Meta:
        model = Paciente
        fields = [
            "nombre_completo",
            "rut",
            "fecha_nacimiento",
            "diagnosticos",
            "nombre_cuidador",
            "telefono_cuidador",
            "estado",
            "direccion",
            "establecimiento_educacional",
            "observaciones_generales",
        ]
        widgets = {
            "nombre_completo": forms.TextInput(attrs={"class": CAMPO_CLASES, "placeholder": "Nombre completo"}),
            "rut": forms.TextInput(attrs={"class": CAMPO_CLASES, "placeholder": "12.345.678-9"}),
            "diagnosticos": forms.CheckboxSelectMultiple,
            "nombre_cuidador": forms.TextInput(attrs={"class": CAMPO_CLASES}),
            "telefono_cuidador": forms.TextInput(attrs={"class": CAMPO_CLASES, "placeholder": "+56 9 1234 5678"}),
            "estado": forms.Select(attrs={"class": CAMPO_CLASES}),
            "direccion": forms.TextInput(attrs={"class": CAMPO_CLASES}),
            "establecimiento_educacional": forms.TextInput(attrs={"class": CAMPO_CLASES}),
            "observaciones_generales": forms.Textarea(attrs={"class": CAMPO_CLASES, "rows": 4}),
        }


class DiagnosticoForm(forms.ModelForm):
    class Meta:
        model = Diagnostico
        fields = ["nombre"]
        widgets = {"nombre": forms.TextInput(attrs={"class": CAMPO_CLASES})}
