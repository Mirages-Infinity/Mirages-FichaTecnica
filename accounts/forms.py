from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm

from .models import Especialidad, Usuario

CAMPO_CLASES = "input-field"


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Usuario",
        widget=forms.TextInput(attrs={"class": CAMPO_CLASES, "autofocus": True, "placeholder": "Usuario"}),
    )
    password = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput(attrs={"class": CAMPO_CLASES, "placeholder": "Contraseña"}),
    )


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
            "is_active",
        ]
        widgets = {
            "username": forms.TextInput(attrs={"class": CAMPO_CLASES, "placeholder": "usuario de acceso"}),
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
            "username": "Usuario de acceso",
            "first_name": "Nombres",
            "last_name": "Apellidos",
            "is_active": "Activo (puede iniciar sesión)",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["especialidad"].queryset = Especialidad.objects.filter(activa=True)
        self.fields["especialidad"].required = False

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
