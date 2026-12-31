from datetime import datetime, timedelta

import pytest

from stages import Change, stage_hours


def test_one_change():
    start = datetime(2026, 11, 2, 9)
    change = Change(
        start,
        start + timedelta(hours=1),
        start + timedelta(hours=6),
        start + timedelta(hours=6, minutes=30),
    )
    assert stage_hours([change]) == pytest.approx(
        {"coding": 1, "review": 5, "release": 0.5}
    )
