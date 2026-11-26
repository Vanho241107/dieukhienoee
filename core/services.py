from django.db.models import Sum
from .models import ProductionRun, StopEvent, MachineProductSpec
from .oee import calc_oee


def oee_for_run(run):
    """Tính OEE cho 1 bản ghi ProductionRun."""
    stops = StopEvent.objects.filter(
        machine=run.machine, shift=run.shift, date=run.date
    ).select_related("reason")
    planned = sum(s.duration_min for s in stops if s.reason.is_planned)
    unplanned = sum(s.duration_min for s in stops if not s.reason.is_planned)

    spec = MachineProductSpec.objects.get(machine=run.machine, product=run.product)
    return calc_oee(
        run.shift.start_time, run.shift.end_time, run.shift.planned_break_min,
        run.total_count, run.defect_count, float(spec.ideal_cycle_time_sec),
        planned_stop_min=planned, unplanned_stop_min=unplanned,
    )


from datetime import date
from .models import Machine, Line


def dashboard_data(day=None):
    """OEE từng máy trong 1 ngày (gộp các ca/sản phẩm theo trung bình có trọng số thời gian chạy)."""
    day = day or date.today()
    runs = ProductionRun.objects.filter(date=day).select_related(
        "machine__line", "shift", "product")
    rows = []
    for run in runs:
        try:
            r = oee_for_run(run)
        except Exception:
            continue
        rows.append({
            "machine": run.machine.code,
            "line": run.machine.line.code,
            "shift": run.shift.name,
            "product": run.product.code,
            "total": run.total_count,
            "defect": run.defect_count,
            "a": round(r.availability * 100, 1),
            "p": round(r.performance * 100, 1),
            "q": round(r.quality * 100, 1),
            "oee": round(r.oee * 100, 1),
        })

    avg = lambda key: round(sum(x[key] for x in rows) / len(rows), 1) if rows else 0
    summary = {"oee": avg("oee"), "a": avg("a"), "p": avg("p"), "q": avg("q"),
               "total": sum(x["total"] for x in rows),
               "defect": sum(x["defect"] for x in rows)}

    stops = {}
    for s in StopEvent.objects.filter(date=day).select_related("reason"):
        stops[s.reason.name] = stops.get(s.reason.name, 0) + s.duration_min
    top_stops = sorted(stops.items(), key=lambda kv: -kv[1])[:5]

    return {"day": day.strftime("%d/%m/%Y"), "rows": rows,
            "summary": summary, "top_stops": top_stops}