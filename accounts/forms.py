from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm

from core.rut import formatear_rut, rut_valido

from .models import Especialidad, Usuario

CAMPO_CLASES = "input-field"
ATRIBUTOS_RUT = {"data-rut": "1", "placeholder": "12.345.678-9", "maxlength": "12", "inputmode": "text"}


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="RUT",
        widget=forms.TextInput(attrs={"class": CAMPO_CLASES, "autofocus": True, **ATRIBUTOS_RUT}),
    )
    password = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput(attrs={"class": CAMPO_CLASES, "placeholder": "Contraseña"}),
    )

    def clean_username(self):
        valor = self.cleaned_data.get("username", "")
        return formatear_rut(valor)


class CambiarPasswordForm(PasswordChangeForm):
    old_password = forms.CharField(
        label="Contraseña actual",
        widget=forms.PasswordInput(attrs={"class": CAMPO_CLASES}),
    )
    new_password1 = forms.CharField(
        label="Nueva contraseña",
        widget=forms.PasswordInput(attrs={"class": CAMPO_CLASES}),
    )
    new_password2 = forms.CharField(
        label="Repetir nueva contraseña",
        widget=forms.PasswordInput(attrs={"class": CAMPO_CLASES}),
    )


class MedicoForm(forms.ModelForm):
    password = forms.CharField(
        label="Contraseña inicial",
        required=False,
        widget=forms.PasswordInput(attrs={"class": CAMPO_CLASES}),
        help_text="Déjalo en blanco al editar si no quieres cambiar la contraseña.",
    )

    class Meta:
        model = Usuario
        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "telefono",
            "titulo_profesional",
            "especialidad",
            "es_coordinadora_programa",
            "is_active",
        ]
        widgets = {
            "username": forms.TextInput(attrs={"class": CAMPO_CLASES, **ATRIBUTOS_RUT}),
            "first_name": forms.TextInput(attrs={"class": CAMPO_CLASES}),
            "last_name": forms.TextInput(attrs={"class": CAMPO_CLASES}),
            "email": forms.EmailInput(attrs={"class": CAMPO_CLASES}),
            "telefono": forms.TextInput(attrs={"class": CAMPO_CLASES, "placeholder": "+56 9 ..."}),
            "titulo_profesional": forms.TextInput(
                attrs={"class": CAMPO_CLASES, "placeholder": "Ej: Terapeuta Ocupacional"}
            ),
            "especialidad": forms.Select(attrs={"class": CAMPO_CLASES}),
        }
        labels = {
            "username": "RUT (se usa para iniciar sesión)",
            "first_name": "Nombres",
            "last_name": "Apellidos",
            "is_active": "Activo (puede iniciar sesión)",
            "es_coordinadora_programa": "Coordinadora del programa (puede agregar pacientes nuevos)",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["especialidad"].queryset = Especialidad.objects.filter(activa=True)
        self.fields["especialidad"].required = False
        self.fields["especialidad"].empty_label = "Sin especialidad asignada"

    def clean_username(self):
        valor = self.cleaned_data.get("username", "")
        if not rut_valido(valor):
            raise forms.ValidationError("Ingresa un RUT válido, ej: 12.345.678-9.")
        return formatear_rut(valor)

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.rol = Usuario.Rol.MEDICO
        password = self.cleaned_data.get("password")
        if password:
            usuario.set_password(password)
            usuario.debe_cambiar_password = True
        if commit:
            usuario.save()
        return usuario


class EspecialidadForm(forms.ModelForm):
    class Meta:
        model = Especialidad
        fields = ["nombre", "color", "activa"]
        widgets = {
            "nombre": forms.TextInput(attrs={"class": CAMPO_CLASES}),
            "color": forms.Select(attrs={"class": CAMPO_CLASES}),
        }
