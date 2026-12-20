from datetime import datetime, timedelta

import pytest

from dora import Deployment, Report, four_keys

START = datetime(2026, 11, 2)
MONTH = START + timedelta(weeks=4)


def at(days: float, hours: float = 0, minutes: float = 0) -> datetime:
    return START + timedelta(days=days, hours=hours, minutes=minutes)


def test_the_lesson_example():
    deployments = [
        Deployment(at(2 * n + 1), [at(2 * n + 1) - timedelta(hours=20)])
        for n in range(10)
    ]
    deployments.append(
        Deployment(
            at(22), [at(21, hours=4)], failed=True, restored_at=at(22, minutes=40)
        )
    )
    deployments.append(
        Deployment(at(25), [at(24, hours=4)], failed=True, restored_at=at(25, hours=3))
    )
    report = four_keys(deployments, START, MONTH)
    assert report.deployments == 12
    assert report.per_week == pytest.approx(3.0)
    assert report.lead_time_hours == pytest.approx(20.0)
    assert report.change_failure_rate == pytest.approx(2 / 12)
    assert report.time_to_restore_hours == pytest.approx(110 / 60)
    assert report.unresolved_failures == 0


def test_returns_a_report():
    assert isinstance(four_keys([], START, MONTH), Report)


def test_only_the_window_counts():
    deployments = [
        Deployment(
            START - timedelta(seconds=1), [START - timedelta(days=1)], failed=True
        ),
        Deployment(START, [START - timedelta(hours=2)]),
        Deployment(MONTH - timedelta(seconds=1), [MONTH - timedelta(hours=5)]),
        Deployment(MONTH, [MONTH - timedelta(hours=1)], failed=True),
    ]
    report = four_keys(deployments, START, MONTH)
    assert report.deployments == 2
    assert report.change_failure_rate == 0
    assert report.unresolved_failures == 0
    assert report.lead_time_hours == pytest.approx((2 + 5 - 1 / 3600) / 2)


def test_lead_time_is_the_median_over_every_commit():
    deployments = [
        Deployment(at(1), [at(1, hours=-1), at(1, hours=-2), at(1, hours=-3)]),
        Deployment(at(5), [at(5, hours=-100)]),
    ]
    assert four_keys(deployments, START, MONTH).lead_time_hours == pytest.approx(2.5)


def test_a_stuck_change_does_not_move_the_median_much():
    deployments = [Deployment(at(n + 1), [at(n + 1, hours=-1)]) for n in range(4)]
    deployments.append(Deployment(at(10), [at(10) - timedelta(days=30)]))
    assert four_keys(deployments, START, MONTH).lead_time_hours == pytest.approx(1.0)


def test_redeploys_without_commits_count_as_deployments_but_not_for_lead_time():
    deployments = [
        Deployment(at(1)),
        Deployment(at(2)),
        Deployment(at(3), [at(3, hours=-4)]),
    ]
    report = four_keys(deployments, START, START + timedelta(weeks=1))
    assert report.deployments == 3
    assert report.per_week == pytest.approx(3.0)
    assert report.lead_time_hours == pytest.approx(4.0)


def test_no_commit_means_no_lead_time():
    report = four_keys([Deployment(at(1))], START, MONTH)
    assert report.lead_time_hours is None


def test_an_empty_window_reports_none_instead_of_zero():
    report = four_keys([Deployment(at(40), [at(39)])], START, MONTH)
    assert report.deployments == 0
    assert report.per_week == 0
    assert report.lead_time_hours is None
    assert report.change_failure_rate is None
    assert report.time_to_restore_hours is None
    assert report.unresolved_failures == 0


def test_unrestored_failures_are_reported_apart():
    deployments = [
        Deployment(at(1), [at(0)], failed=True, restored_at=at(1, hours=1)),
        Deployment(at(2), [at(1)], failed=True, restored_at=at(2, hours=5)),
        Deployment(at(3), [at(2)], failed=True, restored_at=at(3, hours=6)),
        Deployment(at(4), [at(3)], failed=True),
        Deployment(at(5), [at(4)]),
    ]
    report = four_keys(deployments, START, MONTH)
    assert report.change_failure_rate == pytest.approx(4 / 5)
    assert report.time_to_restore_hours == pytest.approx(5.0)
    assert report.unresolved_failures == 1


def test_only_unrestored_failures_have_no_time_to_restore():
    report = four_keys([Deployment(at(1), [at(0)], failed=True)], START, MONTH)
    assert report.time_to_restore_hours is None
    assert report.unresolved_failures == 1
    assert report.change_failure_rate == 1


def test_per_week_uses_the_window_length():
    deployments = [Deployment(at(n)) for n in range(6)]
    assert four_keys(
        deployments, START, START + timedelta(days=14)
    ).per_week == pytest.approx(3.0)
    assert four_keys(
        deployments, START, START + timedelta(days=7, hours=12)
    ).per_week == pytest.approx(6 / (7.5 / 7))


def test_the_window_must_end_after_it_starts():
    with pytest.raises(ValueError):
        four_keys([], START, START)
    with pytest.raises(ValueError):
        four_keys([], MONTH, START)


def test_the_input_is_not_changed():
    deployments = [Deployment(at(3), [at(2)]), Deployment(at(1), [at(0)])]
    copy = list(deployments)
    four_keys(deployments, START, MONTH)
    assert deployments == copy
