"""Metrics and one wide event around each request. See README.md."""


def route_of(path, templates):
    """The template that matches `path`, or "other"."""
    raise NotImplementedError("todo: write route_of")


def redact(value):
    """A copy of `value` with its secrets hidden."""
    raise NotImplementedError("todo: write redact")


class Event:
    """The fields a handler attaches to its request."""

    def __init__(self):
        self.fields = {}

    def add(self, **fields):
        self.fields.update(fields)


class Telemetry:
    def __init__(self, service, templates, metrics, clock, write):
        self.service = service
        self.templates = templates
        self.metrics = metrics
        self.clock = clock
        self.write = write

    def handle(self, request, handler):
        raise NotImplementedError("todo: write handle")
