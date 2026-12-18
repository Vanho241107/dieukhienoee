from django.db import models


class Line(models.Model):
    code = models.CharField("Mã chuyền / 生产线编号", max_length=20, unique=True)
    name = models.CharField("Tên chuyền / 生产线名称", max_length=100)
    is_active = models.BooleanField("Đang dùng / 启用", default=True)

    class Meta:
        verbose_name = "Chuyền / 生产线"
        verbose_name_plural = "Chuyền / 生产线"

    def __str__(self):
        return f"{self.code} - {self.name}"


class Machine(models.Model):
    line = models.ForeignKey(Line, on_delete=models.PROTECT, related_name="machines",
                             verbose_name="Chuyền / 生产线")
    code = models.CharField("Mã máy / 机器编号", max_length=20, unique=True)
    name = models.CharField("Tên máy / 机器名称", max_length=100)
    is_active = models.BooleanField("Đang dùng / 启用", default=True)

    class Meta:
        verbose_name = "Máy / 机器"
        verbose_name_plural = "Máy / 机器"

    def __str__(self):
        return f"{self.code} - {self.name}"


class Shift(models.Model):
    name = models.CharField("Tên ca / 班次名称", max_length=50)
    start_time = models.TimeField("Giờ bắt đầu / 开始时间")
    end_time = models.TimeField("Giờ kết thúc / 结束时间")
    planned_break_min = models.PositiveIntegerField(
        "Nghỉ có kế hoạch (phút) / 计划休息（分钟）", default=0)

    class Meta:
        verbose_name = "Ca làm việc / 班次"
        verbose_name_plural = "Ca làm việc / 班次"

    def __str__(self):
        return self.name


class Product(models.Model):
    code = models.CharField("Mã sản phẩm / 产品编号", max_length=30, unique=True)
    name = models.CharField("Tên sản phẩm / 产品名称", max_length=100)

    class Meta:
        verbose_name = "Sản phẩm / 产品"
        verbose_name_plural = "Sản phẩm / 产品"

    def __str__(self):
        return f"{self.code} - {self.name}"


class MachineProductSpec(models.Model):
    """Tốc độ chuẩn của 1 máy khi chạy 1 sản phẩm."""
    machine = models.ForeignKey(Machine, on_delete=models.CASCADE,
                                verbose_name="Máy / 机器")
    product = models.ForeignKey(Product, on_delete=models.CASCADE,
                                verbose_name="Sản phẩm / 产品")
    ideal_cycle_time_sec = models.DecimalField(
        "Tốc độ chuẩn (giây/sản phẩm) / 标准节拍（秒/件）", max_digits=8, decimal_places=2
    )

    class Meta:
        unique_together = ("machine", "product")
        verbose_name = "Tốc độ chuẩn / 标准节拍"
        verbose_name_plural = "Tốc độ chuẩn / 标准节拍"

    def __str__(self):
        return f"{self.machine} / {self.product}: {self.ideal_cycle_time_sec}s"


class StopReason(models.Model):
    code = models.CharField("Mã lý do / 原因编号", max_length=20, unique=True)
    name = models.CharField("Lý do dừng / 停机原因", max_length=100)
    is_planned = models.BooleanField("Dừng có kế hoạch / 计划停机", default=False)

    class Meta:
        verbose_name = "Lý do dừng / 停机原因"
        verbose_name_plural = "Lý do dừng / 停机原因"

    def __str__(self):
        return self.name


class ProductionRun(models.Model):
    """Một lượt chạy: 1 máy, 1 ca, 1 ngày, 1 sản phẩm."""
    date = models.DateField("Ngày sản xuất / 生产日期")
    shift = models.ForeignKey(Shift, on_delete=models.PROTECT,
                              verbose_name="Ca / 班次")
    machine = models.ForeignKey(Machine, on_delete=models.PROTECT,
                                verbose_name="Máy / 机器")
    product = models.ForeignKey(Product, on_delete=models.PROTECT,
                                verbose_name="Sản phẩm / 产品")
    total_count = models.PositiveIntegerField("Tổng sản lượng (cái) / 总产量（件）", default=0)
    defect_count = models.PositiveIntegerField("Số sản phẩm lỗi / 不良品数", default=0)
    note = models.CharField("Ghi chú / 备注", max_length=200, blank=True)
    created_by = models.ForeignKey(
        "auth.User", on_delete=models.PROTECT, null=True, blank=True,
        verbose_name="Người nhập / 录入人",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Lượt sản xuất / 生产记录"
        verbose_name_plural = "Lượt sản xuất / 生产记录"
        ordering = ["-date", "shift", "machine"]

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.defect_count > self.total_count:
            raise ValidationError(
                "Số lỗi không được lớn hơn tổng sản lượng. / 不良品数不能大于总产量。")

    def __str__(self):
        return f"{self.date} | {self.shift} | {self.machine}"


class StopEvent(models.Model):
    """Một lần dừng máy trong ca."""
    machine = models.ForeignKey(Machine, on_delete=models.PROTECT,
                                verbose_name="Máy / 机器")
    shift = models.ForeignKey(Shift, on_delete=models.PROTECT,
                              verbose_name="Ca / 班次")
    date = models.DateField("Ngày sản xuất / 生产日期")
    reason = models.ForeignKey(StopReason, on_delete=models.PROTECT,
                               verbose_name="Lý do dừng / 停机原因")
    start_time = models.TimeField("Giờ bắt đầu dừng / 停机开始时间")
    end_time = models.TimeField("Giờ chạy lại / 恢复运行时间")
    send_alert = models.BooleanField("Gửi email cảnh báo / 发送邮件警报", default=False)
    note = models.CharField("Ghi chú / 备注", max_length=200, blank=True)
    created_by = models.ForeignKey(
        "auth.User", on_delete=models.PROTECT, null=True, blank=True,
        verbose_name="Người nhập / 录入人",
    )

    class Meta:
        verbose_name = "Lần dừng máy / 停机记录"
        verbose_name_plural = "Lần dừng máy / 停机记录"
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


class InspectionRecord(models.Model):
    """Phiếu kiểm tra điện tử: nhiệt độ, áp suất của 1 máy."""
    date = models.DateField("Ngày kiểm tra / 检查日期")
    shift = models.ForeignKey(Shift, on_delete=models.PROTECT,
                              verbose_name="Ca / 班次")
    machine = models.ForeignKey(Machine, on_delete=models.PROTECT,
                                verbose_name="Máy / 机器")
    temperature = models.DecimalField("Nhiệt độ (°C) / 温度（°C）", max_digits=6, decimal_places=1)
    pressure = models.DecimalField("Áp suất (bar) / 压力（bar）", max_digits=6, decimal_places=2)
    note = models.CharField("Ghi chú / 备注", max_length=200, blank=True)
    created_by = models.ForeignKey(
        "auth.User", on_delete=models.PROTECT, null=True, blank=True,
        verbose_name="Người nhập / 录入人")
    created_at = models.DateTimeField(auto_now_add=True)

    # Ngưỡng cho phép (sửa theo thực tế nhà máy)
    TEMP_MIN, TEMP_MAX = 20, 80
    PRESSURE_MIN, PRESSURE_MAX = 1, 10

    class Meta:
        verbose_name = "Phiếu kiểm tra / 检查单"
        verbose_name_plural = "Phiếu kiểm tra / 检查单"
        ordering = ["-date", "-created_at"]

    @property
    def is_ok(self):
        return (self.TEMP_MIN <= self.temperature <= self.TEMP_MAX
                and self.PRESSURE_MIN <= self.pressure <= self.PRESSURE_MAX)

    def __str__(self):
        return f"{self.date} | {self.machine} | {self.temperature}°C {self.pressure}bar"