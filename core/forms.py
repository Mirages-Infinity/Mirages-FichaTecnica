from django import forms

from .models import ReporteProblema

CAMPO_CLASES = "input-field"


class ReporteProblemaForm(forms.ModelForm):
    class Meta:
        model = ReporteProblema
        fields = ["titulo", "pagina", "descripcion"]
        labels = {
            "titulo": "Resumen del problema",
        }
        widgets = {
            "titulo": forms.TextInput(attrs={"class": CAMPO_CLASES, "placeholder": "Ej: No se puede guardar una cita"}),
            "pagina": forms.TextInput(attrs={"class": CAMPO_CLASES, "placeholder": "Ej: Agendar cita"}),
            "descripcion": forms.Textarea(
                attrs={"class": CAMPO_CLASES, "rows": 6, "placeholder": "Cuéntanos qué pasó, qué esperabas que pasara y los pasos para reproducirlo."}
            ),
        }
