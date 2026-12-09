from .models import Usuario


def colores_por_profesional():
    """Color (hex) de la especialidad de cada médico activo, para pintar chips/badges."""
    return {
        str(usuario.pk): usuario.especialidad.hex_color if usuario.especialidad else "#94a3b8"
        for usuario in Usuario.objects.filter(rol=Usuario.Rol.MEDICO, is_active=True).select_related("especialidad")
    }
