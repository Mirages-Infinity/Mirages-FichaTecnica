from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

from core.deploy import deploy_webhook

urlpatterns = [
    path("admin/", admin.site.urls),
    path("deploy/webhook/", deploy_webhook, name="deploy_webhook"),
    path("", RedirectView.as_view(pattern_name="core:panel", permanent=False)),
    path("panel/", include("core.urls")),
    path("cuentas/", include("accounts.urls")),
    path("pacientes/", include("pacientes.urls")),
    path("agenda/", include("agenda.urls")),
    path("evoluciones/", include("evoluciones.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
