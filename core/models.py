from django.db import models


class Line(models.Model):
    code = models.CharField("Mã chuyền", max_length=20, unique=True)
    name = models.CharField("Tên chuyền", max_length=100)
    is_active = models.BooleanField("Đang dùng", default=True)

    def __str__(self):
        return f"{self.code} - {self.name}"


class Machine(models.Model):
    line = models.ForeignKey(Line, on_delete=models.PROTECT, related_name="machines")
    code = models.CharField("Mã máy", max_length=20, unique=True)
    name = models.CharField("Tên máy", max_length=100)
    is_active = models.BooleanField("Đang dùng", default=True)

    def __str__(self):
        return f"{self.code} - {self.name}"


class Shift(models.Model):
    name = models.CharField("Tên ca", max_length=50)
    start_time = models.TimeField("Giờ bắt đầu")
    end_time = models.TimeField("Giờ kết thúc")
    planned_break_min = models.PositiveIntegerField("Nghỉ có kế hoạch (phút)", default=0)

    def __str__(self):
        return self.name


class Product(models.Model):
    code = models.CharField("Mã sản phẩm", max_length=30, unique=True)
    name = models.CharField("Tên sản phẩm", max_length=100)

    def __str__(self):
        return f"{self.code} - {self.name}"


class MachineProductSpec(models.Model):
    """Tốc độ chuẩn của 1 máy khi chạy 1 sản phẩm."""
    machine = models.ForeignKey(Machine, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    ideal_cycle_time_sec = models.DecimalField(
        "Ideal cycle time (giây/sản phẩm)", max_digits=8, decimal_places=2
    )

    class Meta:
        unique_together = ("machine", "product")

    def __str__(self):
        return f"{self.machine} / {self.product}: {self.ideal_cycle_time_sec}s"


class StopReason(models.Model):
    code = models.CharField("Mã lý do", max_length=20, unique=True)
    name = models.CharField("Lý do dừng", max_length=100)
    is_planned = models.BooleanField("Dừng có kế hoạch", default=False)

    def __str__(self):
        return self.name

class ProductionRun(models.Model):
    """Một lượt chạy: 1 máy, 1 ca, 1 ngày, 1 sản phẩm."""
    date = models.DateField("Ngày sản xuất")
    shift = models.ForeignKey(Shift, on_delete=models.PROTECT)
    machine = models.ForeignKey(Machine, on_delete=models.PROTECT)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    total_count = models.PositiveIntegerField("Tổng sản lượng (cái)", default=0)
    defect_count = models.PositiveIntegerField("Số sản phẩm lỗi", default=0)
    note = models.CharField("Ghi chú", max_length=200, blank=True)
    created_by = models.ForeignKey(
        "auth.User", on_delete=models.PROTECT, null=True, blank=True,
        verbose_name="Người nhập",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Lượt sản xuất"
        verbose_name_plural = "Lượt sản xuất"
        ordering = ["-date", "shift", "machine"]

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.defect_count > self.total_count:
            raise ValidationError("Số lỗi không được lớn hơn tổng sản lượng.")

    def __str__(self):
        return f"{self.date} | {self.shift} | {self.machine}"

class StopEvent(models.Model):
    """Một lần dừng máy trong ca."""
    machine = models.ForeignKey(Machine, on_delete=models.PROTECT)
    shift = models.ForeignKey(Shift, on_delete=models.PROTECT)
    date = models.DateField("Ngày sản xuất")
    reason = models.ForeignKey(StopReason, on_delete=models.PROTECT)
    start_time = models.TimeField("Giờ bắt đầu dừng")
    end_time = models.TimeField("Giờ chạy lại")
    note = models.CharField("Ghi chú", max_length=200, blank=True)
    created_by = models.ForeignKey(
        "auth.User", on_delete=models.PROTECT, null=True, blank=True,
        verbose_name="Người nhập",
    )

    class Meta:
        verbose_name = "Lần dừng máy"
        verbose_name_plural = "Lần dừng máy"
        ordering = ["-date", "start_time"]

    @property
    def duration_min(self):
        from datetime import datetime, date, timedelta
        s = datetime.combine(date.today(), self.start_time)
        e = datetime.combine(date.today(), self.end_time)
        if e < s:
            e += timedelta(days=1)
        return round((e - s).total_seconds() / 60, 1)

    def __str__(self):
        return f"{self.machine} dừng {self.start_time}-{self.end_time} ({self.reason})"