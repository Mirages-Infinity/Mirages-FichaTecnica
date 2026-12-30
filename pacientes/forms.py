from django import forms

from core.rut import formatear_rut, rut_valido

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
            "diagnostico_otro_detalle",
            "grado_tea",
            "nombre_cuidador",
            "rut_cuidador",
            "parentesco_cuidador",
            "parentesco_cuidador_otro",
            "telefono_cuidador",
            "estado",
            "direccion",
            "establecimiento_educacional",
            "observaciones_generales",
        ]
        widgets = {
            "nombre_completo": forms.TextInput(attrs={"class": CAMPO_CLASES, "placeholder": "Nombre completo"}),
            "rut": forms.TextInput(attrs={"class": CAMPO_CLASES, "data-rut": "1", "placeholder": "12.345.678-9", "maxlength": "12"}),
            "diagnosticos": forms.CheckboxSelectMultiple,
            "diagnostico_otro_detalle": forms.TextInput(
                attrs={"class": CAMPO_CLASES, "placeholder": "Especifica el otro diagnóstico"}
            ),
            "grado_tea": forms.Select(attrs={"class": CAMPO_CLASES}),
            "nombre_cuidador": forms.TextInput(attrs={"class": CAMPO_CLASES}),
            "rut_cuidador": forms.TextInput(attrs={"class": CAMPO_CLASES, "data-rut": "1", "placeholder": "12.345.678-9", "maxlength": "12"}),
            "parentesco_cuidador": forms.Select(attrs={"class": CAMPO_CLASES}),
            "parentesco_cuidador_otro": forms.TextInput(
                attrs={"class": CAMPO_CLASES, "placeholder": "Especifica el parentesco"}
            ),
            "telefono_cuidador": forms.TextInput(attrs={"class": CAMPO_CLASES, "placeholder": "+56 9 1234 5678"}),
            "estado": forms.Select(attrs={"class": CAMPO_CLASES}),
            "direccion": forms.TextInput(attrs={"class": CAMPO_CLASES}),
            "establecimiento_educacional": forms.TextInput(attrs={"class": CAMPO_CLASES}),
            "observaciones_generales": forms.Textarea(attrs={"class": CAMPO_CLASES, "rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["grado_tea"].required = False
        self.fields["grado_tea"].choices = [("", "No aplica")] + list(Paciente.GradoTEA.choices)
        self.fields["rut_cuidador"].required = False
        self.fields["diagnostico_otro_detalle"].required = False
        self.fields["parentesco_cuidador"].required = False
        self.fields["parentesco_cuidador"].choices = [("", "Selecciona...")] + list(Paciente.Parentesco.choices)
        self.fields["parentesco_cuidador_otro"].required = False

    def clean_rut(self):
        valor = self.cleaned_data.get("rut", "")
        if not rut_valido(valor):
            raise forms.ValidationError("Ingresa un RUT válido, ej: 12.345.678-9.")
        return formatear_rut(valor)

    def clean_rut_cuidador(self):
        valor = self.cleaned_data.get("rut_cuidador", "")
        if not valor:
            return valor
        if not rut_valido(valor):
            raise forms.ValidationError("Ingresa un RUT válido, ej: 12.345.678-9.")
        return formatear_rut(valor)


class DiagnosticoForm(forms.ModelForm):
    class Meta:
        model = Diagnostico
        fields = ["nombre"]
        widgets = {"nombre": forms.TextInput(attrs={"class": CAMPO_CLASES})}
