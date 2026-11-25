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