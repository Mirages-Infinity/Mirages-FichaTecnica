from django.conf import settings


def identidad_centro(request):
    return {
        "NOMBRE_CENTRO": settings.NOMBRE_CENTRO,
        "NOMBRE_PROGRAMA": settings.NOMBRE_PROGRAMA,
    }
