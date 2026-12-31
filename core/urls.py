from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.panel, name="panel"),
    path("reportar-problema/", views.reportar_problema, name="reportar_problema"),
    path("reportes-problemas/", views.lista_reportes, name="lista_reportes"),
    path("reportes-problemas/<int:pk>/estado/", views.cambiar_estado_reporte, name="cambiar_estado_reporte"),
]
