"""Metrics and one wide event around each request. See README.md."""

import json
import re

HIDDEN = "[redacted]"
SECRET_KEYS = ("password", "token", "secret", "authorization", "cookie")
BEARER = re.compile(r"(Bearer )\S+")
QUERY = re.compile(r"([?&](?:token|key)=)[^&\s]*")


def route_of(path, templates):
    """The template that matches `path`, or "other"."""
    segments = path.split("?")[0].split("/")
    for template in templates:
        parts = template.split("/")
        if len(parts) == len(segments) and all(
            (part.startswith("{") and part.endswith("}") and segment) or part == segment
            for part, segment in zip(parts, segments)
        ):
            return template
    return "other"


def redact(value):
    """A copy of `value` with its secrets hidden."""
    if isinstance(value, dict):
        return {
            key: HIDDEN if any(word in str(key).lower() for word in SECRET_KEYS) else redact(item)
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [redact(item) for item in value]
    if isinstance(value, str):
        return QUERY.sub(rf"\1{HIDDEN}", BEARER.sub(rf"\1{HIDDEN}", value))
    return value


class Event:
    """The fields a handler attaches to its request."""

    def __init__(self):
        self.fields = {}

    def add(self, **fields):
        self.fields.update(fields)


def trace_id(headers):
    parts = headers.get("traceparent", "").split("-")
    return parts[1] if len(parts) > 1 else None


class Telemetry:
    def __init__(self, service, templates, metrics, clock, write):
        self.service = service
        self.templates = templates
        self.metrics = metrics
        self.clock = clock
        self.write = write

    def handle(self, request, handler):
        event = Event()
        status, failure = 500, {}
        self.metrics.add("http_requests_in_flight", 1)
        start = self.clock()
        try:
            response = handler(request, event)
            status = response["status"]
            return response
        except Exception as problem:
            failure = {"error": type(problem).__name__}
            raise
        finally:
            seconds = self.clock() - start
            self.metrics.add("http_requests_in_flight", -1)
            self._record(request, event, status, seconds, failure)

    def _record(self, request, event, status, seconds, failure):
        route = route_of(request["path"], self.templates)
        labels = {"method": request["method"], "route": route, "code": str(status)}
        self.metrics.add("http_requests_total", 1, **labels)
        self.metrics.observe("http_request_duration_seconds", seconds, **labels)
        fields = {
            **event.fields,
            "service": self.service,
            "level": "error" if status >= 500 else "info",
            "msg": "request",
            "method": request["method"],
            "path": request["path"],
            "route": route,
            "status": status,
            "duration_ms": round(seconds * 1000, 1),
            "trace_id": trace_id(request["headers"]),
            **failure,
        }
        self.write(json.dumps(redact(fields)))
