from dataclasses import dataclass
from datetime import datetime, date, timedelta


def _minutes_between(start, end):
    """Số phút giữa 2 giờ (xử lý ca qua nửa đêm)."""
    s = datetime.combine(date.today(), start)
    e = datetime.combine(date.today(), end)
    if e <= s:
        e += timedelta(days=1)
    return (e - s).total_seconds() / 60


@dataclass
class OEEResult:
    planned_min: float        # thời gian kế hoạch sau khi trừ nghỉ & dừng có KH
    run_min: float            # thời gian chạy thực
    availability: float
    performance: float
    quality: float
    oee: float


def calc_oee(shift_start, shift_end, planned_break_min,
             total_count, defect_count, ideal_cycle_sec,
             planned_stop_min=0.0, unplanned_stop_min=0.0):
    """Tính OEE cho 1 máy trong 1 ca. Trả về các tỉ lệ 0..1."""
    if total_count < 0 or defect_count < 0 or defect_count > total_count:
        raise ValueError("Sản lượng/lỗi không hợp lệ")
    if ideal_cycle_sec <= 0:
        raise ValueError("Tốc độ chuẩn phải > 0")

    shift_min = _minutes_between(shift_start, shift_end) - planned_break_min
    planned_min = shift_min - planned_stop_min
    if planned_min <= 0:
        return OEEResult(0, 0, 0, 0, 0, 0)

    run_min = max(planned_min - unplanned_stop_min, 0)
    availability = run_min / planned_min

    if run_min == 0:
        performance = 0.0
    else:
        performance = min((total_count * ideal_cycle_sec) / (run_min * 60), 1.0)

    quality = (total_count - defect_count) / total_count if total_count else 0.0
    oee = availability * performance * quality
    return OEEResult(planned_min, run_min, availability, performance, quality, oee)