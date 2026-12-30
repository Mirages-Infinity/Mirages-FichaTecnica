from django.urls import path

from . import views

app_name = "pacientes"

urlpatterns = [
    path("", views.lista_pacientes, name="lista"),
    path("nuevo/", views.crear_paciente, name="crear"),
    path("cuidadores/", views.lista_cuidadores, name="lista_cuidadores"),
    path("cuidadores/<int:pk>/", views.detalle_cuidador, name="detalle_cuidador"),
    path("<int:pk>/", views.detalle_paciente, name="detalle"),
    path("<int:pk>/editar/", views.editar_paciente, name="editar"),
    path("<int:pk>/alternar-estado/", views.alternar_estado_paciente, name="alternar_estado"),
    path("<int:pk>/eliminar/", views.eliminar_paciente, name="eliminar"),
    path("diagnosticos/", views.gestion_diagnosticos, name="diagnosticos"),
    path("diagnosticos/<int:pk>/eliminar/", views.eliminar_diagnostico, name="eliminar_diagnostico"),
]
