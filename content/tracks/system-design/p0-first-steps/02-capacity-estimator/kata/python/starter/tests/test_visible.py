import pytest
from availability import parallel
from estimates import requests_per_second


def test_ten_million_users_with_twenty_requests_a_day():
    assert requests_per_second(10_000_000, 20) == 2315


def test_two_replicas_at_99_percent():
    assert parallel(0.99, 2) == pytest.approx(0.9999, abs=1e-12)
