"""The error budget office: reference for stage 1. See the stage README."""

import re
import tomllib
from dataclasses import dataclass

NAME = re.compile(r"[a-z][a-z0-9-]*")
KEYS = {"name", "service", "owner", "objective", "window_days", "kind", "slice_good", "min_bad"}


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
        return round(1 - self.objective / 100, 9)


def is_number(value):
    return isinstance(value, int | float) and not isinstance(value, bool)


def is_count(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 1


def problems(entry):
    """What is wrong with one entry, in the order of the fields."""
    if not isinstance(entry.get("name"), str) or not NAME.fullmatch(entry["name"]):
        yield "name must be lower case words with hyphens"
    for key in ("service", "owner"):
        if not isinstance(entry.get(key), str) or not entry[key].strip():
            yield f"{key} is missing"
    objective = entry.get("objective")
    if not is_number(objective) or not 0 < objective < 100:
        yield "objective must be a percentage between 0 and 100, both excluded"
    if not is_count(entry.get("window_days", 30)) or entry.get("window_days", 30) > 90:
        yield "window_days must be a whole number from 1 to 90"
    kind = entry.get("kind", "events")
    if kind not in ("events", "slices"):
        yield "kind must be events or slices"
    good = entry.get("slice_good")
    if kind == "slices" and (not is_number(good) or not 0 < good <= 100):
        yield "slice_good must be a percentage above 0 when kind is slices"
    if kind == "events" and good is not None:
        yield "slice_good is only for slices"
    if not is_count(entry.get("min_bad", 1)):
        yield "min_bad must be a whole number from 1"
    for key in sorted(entry.keys() - KEYS):
        yield f"unknown field {key}"


def load_spec(text):
    """The objectives in a TOML text, by name."""
    try:
        document = tomllib.loads(text)
    except tomllib.TOMLDecodeError as error:
        raise SpecError([f"not TOML: {error}"]) from None
    entries = document.get("slo")
    if not isinstance(entries, list) or not entries:
        raise SpecError(["no [[slo]] found"])
    errors, slos = [], {}
    for position, entry in enumerate(entries, 1):
        name = entry.get("name")
        label = name if isinstance(name, str) and name else f"slo {position}"
        found = list(problems(entry))
        if name in slos:
            found.append("the name is used twice")
        errors += [f"{label}: {problem}" for problem in found]
        if not found:
            slos[name] = Slo(**entry)
    if errors:
        raise SpecError(errors)
    return slos
