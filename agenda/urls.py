from django.urls import path

from . import views

app_name = "agenda"

urlpatterns = [
    path("", views.calendario, name="calendario"),
    path("eventos.json", views.eventos_json, name="eventos_json"),
    path("citas/nueva/", views.crear_cita, name="crear_cita"),
    path("citas/<int:pk>/editar/", views.editar_cita, name="editar_cita"),
    path("citas/<int:pk>/eliminar/", views.eliminar_cita, name="eliminar_cita"),
    path("citas/<int:pk>/estado/", views.cambiar_estado_asistencia, name="cambiar_estado_asistencia"),
    path("mi-horario/", views.mi_horario, name="mi_horario"),
    path("mi-horario/bloqueos/<int:pk>/eliminar/", views.eliminar_bloqueo, name="eliminar_bloqueo"),
    path("reportes/", views.reportes, name="reportes"),
]
