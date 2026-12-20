from datetime import datetime, timedelta

from dora import Deployment, four_keys

START = datetime(2026, 11, 2)


def test_two_deployments_in_one_week():
    deployments = [
        Deployment(START + timedelta(days=1), [START + timedelta(hours=20)]),
        Deployment(
            START + timedelta(days=3),
            [START + timedelta(days=2)],
            failed=True,
            restored_at=START + timedelta(days=3, hours=2),
        ),
    ]
    report = four_keys(deployments, START, START + timedelta(weeks=1))
    assert report.deployments == 2
    assert report.per_week == 2.0
    assert report.lead_time_hours == 14.0
    assert report.change_failure_rate == 0.5
    assert report.time_to_restore_hours == 2.0
    assert report.unresolved_failures == 0
