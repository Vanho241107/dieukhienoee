from django.contrib import admin
from .models import Line, Machine, Shift, Product, MachineProductSpec, StopReason


@admin.register(Machine)
class MachineAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "line", "is_active")
    list_filter = ("line", "is_active")


@admin.register(MachineProductSpec)
class SpecAdmin(admin.ModelAdmin):
    list_display = ("machine", "product", "ideal_cycle_time_sec")


admin.site.register([Line, Shift, Product, StopReason])