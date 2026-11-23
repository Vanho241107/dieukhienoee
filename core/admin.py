from django.contrib import admin
from .models import (Line, Machine, Shift, Product, MachineProductSpec,
                     StopReason, ProductionRun, StopEvent)

@admin.register(Machine)
class MachineAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "line", "is_active")
    list_filter = ("line", "is_active")


@admin.register(MachineProductSpec)
class SpecAdmin(admin.ModelAdmin):
    list_display = ("machine", "product", "ideal_cycle_time_sec")


admin.site.register([Line, Shift, Product, StopReason])
@admin.register(ProductionRun)
class ProductionRunAdmin(admin.ModelAdmin):
    list_display = ("date", "shift", "machine", "product", "total_count", "defect_count", "created_by")
    list_filter = ("date", "shift", "machine__line", "machine")
    exclude = ("created_by",)

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(StopEvent)
class StopEventAdmin(admin.ModelAdmin):
    list_display = ("date", "shift", "machine", "reason", "start_time", "end_time", "duration_min")
    list_filter = ("date", "shift", "machine", "reason")
    exclude = ("created_by",)

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)