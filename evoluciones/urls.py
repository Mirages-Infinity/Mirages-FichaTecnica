from django.urls import path

from . import views

app_name = "evoluciones"

urlpatterns = [
    path("pacientes/<int:paciente_pk>/nueva/", views.crear_evolucion, name="crear"),
    path("<int:pk>/editar/", views.editar_evolucion, name="editar"),
    path("adjuntos/<int:pk>/eliminar/", views.eliminar_adjunto, name="eliminar_adjunto"),
]
