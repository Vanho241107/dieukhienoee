from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", RedirectView.as_view(url="/dashboard/", permanent=False)),
    path("", include("core.urls")),
    path("i18n/", include("django.conf.urls.i18n")),
]
LOGIN_URL = "/admin/login/"