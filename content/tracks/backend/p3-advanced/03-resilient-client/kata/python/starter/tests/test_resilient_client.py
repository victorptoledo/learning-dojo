from circuit_breaker import CircuitBreaker
from resilient_client import ResilientClient
from retry_policy import RetryPolicy


def test_a_working_call_is_returned():
    client = ResilientClient(
        RetryPolicy(3, 0.01, 2, 1), CircuitBreaker(5, 10), lambda seconds: None
    )
    assert client.execute(lambda: "pong") == "pong"
