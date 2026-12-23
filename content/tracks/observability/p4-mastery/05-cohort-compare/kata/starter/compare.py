"""What bad events have that good ones do not. See README.md."""

from dataclasses import dataclass

THRESHOLD = 0.2


@dataclass(frozen=True)
class Finding:
    key: str
    value: object
    bad_share: float
    good_share: float
    bad_count: int

    @property
    def difference(self):
        return self.bad_share - self.good_share


def label(value, bounds):
    """The value as it is compared: itself, or its bucket."""
    raise NotImplementedError("todo: write label")


def compare(events, is_bad, bounds=None, ignore=(), min_bad=5):
    """What stands out among the bad events, most telling first."""
    raise NotImplementedError("todo: write compare")


def explain(events, is_bad, **options):
    """The findings that still stand after the earlier ones are removed."""
    raise NotImplementedError("todo: write explain")
