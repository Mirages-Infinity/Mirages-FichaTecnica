from django import forms

from accounts.models import Usuario

from .models import Evolucion

CAMPO_CLASES = "input-field"


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    """Permite subir varios archivos en un solo campo (patrón recomendado por Django)."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            return [single_file_clean(d, initial) for d in data]
        return single_file_clean(data, initial)


class EvolucionForm(forms.ModelForm):
    profesionales = forms.ModelMultipleChoiceField(
        queryset=Usuario.objects.filter(rol=Usuario.Rol.MEDICO, is_active=True),
        widget=forms.CheckboxSelectMultiple,
    )
    fecha_atencion = forms.DateField(
        widget=forms.DateInput(attrs={"class": CAMPO_CLASES, "type": "date"}, format="%Y-%m-%d"),
        input_formats=["%Y-%m-%d"],
    )
    hora_atencion = forms.TimeField(
        widget=forms.TimeInput(attrs={"class": CAMPO_CLASES, "type": "time"}, format="%H:%M"),
        input_formats=["%H:%M", "%H:%M:%S"],
    )

    class Meta:
        model = Evolucion
        fields = ["profesionales", "fecha_atencion", "hora_atencion", "lugar", "destinatario", "descripcion"]
        widgets = {
            "lugar": forms.Select(attrs={"class": CAMPO_CLASES}),
            "destinatario": forms.RadioSelect,
            "descripcion": forms.Textarea(
                attrs={"class": CAMPO_CLASES, "rows": 8, "placeholder": "Objetivos trabajados, avances y observaciones..."}
            ),
        }


class AdjuntoForm(forms.Form):
    archivos = MultipleFileField(
        required=False,
        widget=MultipleFileInput(attrs={"class": CAMPO_CLASES, "multiple": True}),
        label="Adjuntar documentos o imágenes",
    )
