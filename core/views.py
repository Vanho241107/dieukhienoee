from django.conf import settings
from django.http import HttpResponseForbidden
from datetime import datetime
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from .services import dashboard_data


@login_required 
def dashboard(request):
    return render(request, "core/dashboard.html")


@login_required
def dashboard_api(request):
    day = None
    raw = request.GET.get("date")
    if raw:
        try:
            day = datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            day = None
    return JsonResponse(dashboard_data(day))

def dashboard_view(request):
    if request.GET.get("key") != settings.DASHBOARD_KEY:
        return HttpResponseForbidden("Sai mã")
    return render(request, "core/dashboard.html", {"key": request.GET.get("key")})


def dashboard_view_data(request):
    if request.GET.get("key") != settings.DASHBOARD_KEY:
        return HttpResponseForbidden("Sai mã")
    from datetime import datetime
    day = None
    raw = request.GET.get("date")
    if raw:
        try:
            day = datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            pass
    return JsonResponse(dashboard_data(day))