"""Objectives, error budgets and decisions. Times are whole minutes. See README.md."""

from dataclasses import dataclass


class SpecError(ValueError):
    """The specification is wrong; `errors` has every problem found."""

    def __init__(self, errors):
        super().__init__("; ".join(errors))
        self.errors = errors


@dataclass(frozen=True)
class Slo:
    name: str
    service: str
    owner: str
    objective: float
    window_days: int = 30
    kind: str = "events"
    slice_good: float | None = None
    min_bad: int = 1

    @property
    def allowed(self):
        """The share that may be bad, such as 0.001."""
        raise NotImplementedError("todo: write allowed")


def load_spec(text):
    """The objectives in a TOML text, by name."""
    raise NotImplementedError("todo: write load_spec")
