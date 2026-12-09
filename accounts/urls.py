from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("login/", views.CentroLoginView.as_view(), name="login"),
    path("logout/", views.CentroLogoutView.as_view(), name="logout"),
    path("cambiar-password/", views.cambiar_password, name="cambiar_password"),
    path("medicos/", views.lista_medicos, name="lista_medicos"),
    path("medicos/nuevo/", views.crear_medico, name="crear_medico"),
    path("medicos/<int:pk>/editar/", views.editar_medico, name="editar_medico"),
    path("medicos/<int:pk>/alternar-estado/", views.alternar_estado_medico, name="alternar_estado_medico"),
    path("medicos/<int:pk>/eliminar/", views.eliminar_medico, name="eliminar_medico"),
    path("especialidades/", views.lista_especialidades, name="lista_especialidades"),
    path("especialidades/<int:pk>/editar/", views.editar_especialidad, name="editar_especialidad"),
    path("especialidades/<int:pk>/eliminar/", views.eliminar_especialidad, name="eliminar_especialidad"),
]
