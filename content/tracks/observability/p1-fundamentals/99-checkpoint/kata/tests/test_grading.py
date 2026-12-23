import copy
import json

import pytest
from metrics import Metrics
from telemetry import Telemetry, redact, route_of

TEMPLATES = ["/", "/pay", "/orders/{id}", "/orders/{id}/items/{item}"]


class Shop:
    """A Telemetry with a clock the handlers move by hand."""

    def __init__(self):
        self.now = 100.0
        self.lines = []
        self.metrics = Metrics()
        self.telemetry = Telemetry(
            "shop", TEMPLATES, self.metrics, lambda: self.now, self.lines.append
        )

    def call(self, path="/pay", status=200, took=0.2, raises=None, headers=None, **fields):
        def handler(request, event):
            self.during = self.metrics.get("http_requests_in_flight")
            event.add(**fields)
            self.now += took
            if raises:
                raise raises
            return {"status": status, "body": "ok"}

        request = {"method": "POST", "path": path, "headers": headers or {}}
        return self.telemetry.handle(request, handler)

    @property
    def event(self):
        assert len(self.lines) == 1, "one event per request"
        assert "\n" not in self.lines[0]
        return json.loads(self.lines[0])


@pytest.fixture
def shop():
    return Shop()


@pytest.mark.parametrize(
    ("path", "route"),
    [
        ("/", "/"),
        ("/pay?x=1", "/pay"),
        ("/orders/8812", "/orders/{id}"),
        ("/orders/8812/items/3", "/orders/{id}/items/{item}"),
        ("/orders/", "other"),
        ("/orders/1/items", "other"),
        ("/wp-admin.php", "other"),
    ],
)
def test_route_of(path, route):
    assert route_of(path, TEMPLATES) == route


def test_redact_hides_secret_keys_at_any_depth():
    value = {"a": [{"userPassword": "x", "ok": 1}], "Set-Cookie": ["s=1"], "api_token": None}
    before = copy.deepcopy(value)
    assert redact(value) == {
        "a": [{"userPassword": "[redacted]", "ok": 1}],
        "Set-Cookie": "[redacted]",
        "api_token": "[redacted]",
    }
    assert value == before


def test_redact_hides_secrets_inside_text():
    assert redact("sent Bearer abc.def to x") == "sent Bearer [redacted] to x"
    assert redact("/a?key=123&x=1&token=zz") == "/a?key=[redacted]&x=1&token=[redacted]"
    assert redact("/a?monkey=1") == "/a?monkey=1"


def test_handle_returns_the_response(shop):
    assert shop.call() == {"status": 200, "body": "ok"}


def test_metrics_use_the_template_and_never_the_path(shop):
    shop.call("/orders/1")
    shop.call("/orders/2", took=0.3)
    shop.call("/.env", status=404)
    labels = {"method": "POST", "route": "/orders/{id}", "code": "200"}
    assert shop.metrics.get("http_requests_total", **labels) == 2
    assert shop.metrics.get("http_request_duration_seconds_count", **labels) == 2
    assert shop.metrics.get("http_request_duration_seconds_sum", **labels) == pytest.approx(0.5)
    assert shop.metrics.series("http_requests_total") == [
        labels,
        {"method": "POST", "route": "other", "code": "404"},
    ]


def test_the_gauge_is_up_during_the_request_and_down_after(shop):
    shop.call()
    assert shop.during == 1
    assert shop.metrics.get("http_requests_in_flight") == 0


def test_the_event_has_the_standard_fields_and_the_handlers(shop):
    trace = "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01"
    shop.call("/orders/7", took=0.12345, headers={"traceparent": trace}, tier="gold", items=3)
    assert shop.event == {
        "service": "shop",
        "level": "info",
        "msg": "request",
        "method": "POST",
        "path": "/orders/7",
        "route": "/orders/{id}",
        "status": 200,
        "duration_ms": 123.5,
        "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736",
        "tier": "gold",
        "items": 3,
    }


def test_without_a_traceparent_the_trace_id_is_null(shop):
    shop.call()
    assert shop.event["trace_id"] is None


def test_a_handler_cannot_replace_a_standard_field(shop):
    shop.call(status=503, level="info", service="fake")
    assert shop.event["level"] == "error"
    assert shop.event["service"] == "shop"


def test_a_client_error_is_not_an_error_event(shop):
    shop.call(status=404)
    assert shop.event["level"] == "info"


def test_the_event_is_redacted(shop):
    shop.call("/pay?token=s3cret", card_token="tok_1", note="used Bearer s3cret")
    assert "s3cret" not in shop.lines[0]
    assert "tok_1" not in shop.lines[0]


def test_a_line_feed_cannot_forge_a_second_line(shop):
    shop.call(name="ana\n{\"level\": \"info\"}")
    assert shop.event["name"].startswith("ana\n")


def test_an_exception_is_recorded_and_reaches_the_caller(shop):
    problem = KeyError("cart")
    with pytest.raises(KeyError) as caught:
        shop.call(raises=problem, tier="gold")
    assert caught.value is problem
    assert shop.metrics.get("http_requests_in_flight") == 0
    labels = {"method": "POST", "route": "/pay", "code": "500"}
    assert shop.metrics.get("http_requests_total", **labels) == 1
    event = shop.event
    assert (event["status"], event["level"], event["error"]) == (500, "error", "KeyError")
    assert event["tier"] == "gold"
