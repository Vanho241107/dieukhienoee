from django.contrib import admin
from .models import (Line, Machine, Shift, Product, MachineProductSpec,
                     StopReason, ProductionRun, StopEvent,InspectionRecord)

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
    list_display = ("date", "shift", "machine", "product", "total_count", "defect_count", "oee_pct", "created_by")
    list_filter = ("date", "shift", "machine__line", "machine")
    exclude = ("created_by",)

    @admin.display(description="OEE (%)")
    def oee_pct(self, obj):
        from .services import oee_for_run
        try:
            return f"{oee_for_run(obj).oee * 100:.1f}"
        except Exception:
            return "-"
        
    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(StopEvent)
class StopEventAdmin(admin.ModelAdmin):
    list_display = ("date", "shift", "machine", "reason", "start_time", "end_time", "duration")
    list_filter = ("date", "shift", "machine", "reason")
    exclude = ("created_by",)

    @admin.display(description="Thời lượng (phút) / 时长（分钟）")
    def duration(self, obj):
        return obj.duration_min

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

@admin.register(InspectionRecord)
class InspectionRecordAdmin(admin.ModelAdmin):
    list_display = ("date", "shift", "machine", "temperature", "pressure", "ket_qua", "created_by")
    list_filter = ("date", "shift", "machine")
    exclude = ("created_by",)

    @admin.display(description="Kết quả / 结果", boolean=True)
    def ket_qua(self, obj):
        return obj.is_ok

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

from django.contrib.auth.models import Group, User
from django.contrib.auth.admin import GroupAdmin, UserAdmin

Group._meta.verbose_name = "Nhóm / 用户组"
Group._meta.verbose_name_plural = "Các nhóm / 用户组"
User._meta.verbose_name = "Người dùng / 用户"
User._meta.verbose_name_plural = "Người sử dụng / 用户"