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