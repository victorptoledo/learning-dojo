"""Stage 3 contract: the legal clocks that start when you become aware of a breach."""

from datetime import UTC, date, datetime

import pytest

from incident import clock, deadlines, working_days_end

CHRISTMAS = {date(2026, 12, 25)}
FRIDAY_EVENING = datetime(2026, 12, 18, 22, 0, tzinfo=UTC)


def test_gdpr_is_72_hours_and_lgpd_three_working_days():
    result = deadlines(FRIDAY_EVENING, [{"country": "DE", "personal_data": True},
                                        {"country": "BR", "personal_data": True}], CHRISTMAS)
    assert result == {
        "gdpr": datetime(2026, 12, 21, 22, 0, tzinfo=UTC),
        "lgpd": datetime(2026, 12, 24, 2, 59, 59, tzinfo=UTC),
    }


def test_working_days_skip_weekends_and_holidays_in_brasilia_time():
    late_tuesday = datetime(2026, 12, 23, 1, 0, tzinfo=UTC)
    assert working_days_end(late_tuesday, 3, CHRISTMAS) == datetime(2026, 12, 29, 2, 59, 59, tzinfo=UTC)
    assert working_days_end(late_tuesday, 3, set()) == datetime(2026, 12, 26, 2, 59, 59, tzinfo=UTC)


def test_only_personal_data_in_scope_starts_a_clock():
    assert deadlines(FRIDAY_EVENING, [{"country": "US", "personal_data": True},
                                      {"country": "FR", "personal_data": False}]) == {}
    assert list(deadlines(FRIDAY_EVENING, [{"country": "PT", "personal_data": True}])) == ["gdpr"]
    with pytest.raises(ValueError):
        deadlines(datetime(2026, 12, 18, 22, 0), [])


def test_the_clock_on_the_wall():
    due = deadlines(FRIDAY_EVENING, [{"country": "DE", "personal_data": True},
                                     {"country": "BR", "personal_data": True}], CHRISTMAS)
    assert clock(due, datetime(2026, 12, 21, 12, 0, tzinfo=UTC)) == ["gdpr: due in 10h", "lgpd: due in 62h"]
    assert clock(due, datetime(2026, 12, 23, 12, 0, tzinfo=UTC)) == ["gdpr: overdue by 38h", "lgpd: due in 14h"]
