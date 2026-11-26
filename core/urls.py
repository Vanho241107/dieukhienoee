from django.urls import path
from . import views

urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/data/", views.dashboard_api, name="dashboard_api"),
    path("dashboard/view/", views.dashboard_view, name="dashboard_view"),
    path("dashboard/view/data/", views.dashboard_view_data, name="dashboard_view_data"),
]