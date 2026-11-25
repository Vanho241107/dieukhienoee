import datetime as dt
from core.oee import calc_oee


def test_vi_du_tinh_tay():
    # Ca 06:00-14:00 = 480p, nghỉ 30p -> 450p
    # Dừng ngoài KH 25p -> chạy 425p. A = 425/450
    # 1500 SP x 12.5s = 18750s = 312.5p. P = 312.5/425
    # Q = 1470/1500 = 0.98
    r = calc_oee(dt.time(6), dt.time(14), 30, 1500, 30, 12.5,
                 planned_stop_min=0, unplanned_stop_min=25)
    assert round(r.availability, 4) == round(425 / 450, 4)
    assert round(r.performance, 4) == round(312.5 / 425, 4)
    assert round(r.quality, 4) == 0.98
    assert round(r.oee, 4) == round((425/450) * (312.5/425) * 0.98, 4)


def test_loi_lon_hon_tong():
    import pytest
    with pytest.raises(ValueError):
        calc_oee(dt.time(6), dt.time(14), 30, 100, 200, 12.5)