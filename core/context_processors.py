from django.conf import settings


def identidad_centro(request):
    return {
        "NOMBRE_CENTRO": settings.NOMBRE_CENTRO,
        "NOMBRE_PROGRAMA": settings.NOMBRE_PROGRAMA,
    }


def reportes_pendientes(request):
    usuario = getattr(request, "user", None)
    if usuario and usuario.is_authenticated and usuario.es_admin:
        from .models import ReporteProblema

        total = ReporteProblema.objects.exclude(estado=ReporteProblema.Estado.RESUELTO).count()
        return {"reportes_pendientes_nav": total}
    return {}
