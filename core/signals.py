from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import StopEvent, InspectionRecord
from .notify import notify


@receiver(post_save, sender=StopEvent)
def stop_alert(sender, instance, created, **kwargs):
    print("[signals] StopEvent, created =", created, ", send_alert =", instance.send_alert)
    if created and instance.send_alert:
        notify(
            f"Máy {instance.machine} dừng / 停机\n"
            f"Lý do / 原因: {instance.reason}\n"
            f"Ngày / 日期: {instance.date}\n"
            f"Bắt đầu / 开始: {instance.start_time}"
        )


@receiver(post_save, sender=InspectionRecord)
def inspection_alert(sender, instance, created, **kwargs):
    if created and not instance.is_ok:
        notify(
            f"Máy {instance.machine} kiểm tra không đạt / 检查不合格\n"
            f"Nhiệt độ / 温度: {instance.temperature}\n"
            f"Áp suất / 压力: {instance.pressure}\n"
            f"Ngày / 日期: {instance.date}"
        )