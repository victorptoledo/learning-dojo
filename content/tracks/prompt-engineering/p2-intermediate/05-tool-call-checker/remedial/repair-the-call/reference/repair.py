import re
from dataclasses import dataclass, field
from typing import Any

NUMBER = re.compile(r"[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?")
BOOLEANS = {"true": True, "yes": True, "false": False, "no": False}
TYPES: dict[str, tuple[type, ...]] = {
    "integer": (int,),
    "number": (int, float),
    "boolean": (bool,),
    "string": (str,),
    "array": (list,),
    "object": (dict,),
}


@dataclass
class Repaired:
    arguments: dict[str, Any]
    notes: list[str] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)


def _has_type(value: Any, kind: str) -> bool:
    return isinstance(value, TYPES[kind]) and (kind == "boolean" or not isinstance(value, bool))


def _fits(value: Any, schema: dict[str, Any]) -> bool:
    return _has_type(value, schema["type"]) and ("enum" not in schema or value in schema["enum"])


def _simple(name: str) -> str:
    return re.sub(r"[_\-\s]", "", name).casefold()


def _convert(value: Any, schema: dict[str, Any]) -> Any:
    """The obvious value, or the same one when nothing is obvious."""
    kind = schema["type"]
    text = value.strip() if isinstance(value, str) else ""
    if kind in ("integer", "number") and (match := NUMBER.fullmatch(text)):
        value = float(text.replace(",", "")) if match[1] else int(text.replace(",", ""))
    if kind == "integer" and isinstance(value, float) and value.is_integer():
        return int(value)
    if kind == "boolean":
        return BOOLEANS.get(text.casefold(), value)
    if kind == "string" and _has_type(value, "number"):
        value = str(value)
    if "enum" in schema and isinstance(value, str):
        same = [option for option in schema["enum"] if str(option).casefold() == value.strip().casefold()]
        return same[0] if len(same) == 1 else value
    if kind == "array" and "items" in schema and _fits(value, schema["items"]):
        return [value]
    return value


def _problem(value: Any, schema: dict[str, Any]) -> str:
    if "enum" in schema:
        return f"expected one of {', '.join(map(str, schema['enum']))}, got {value!r}"
    return f"expected {schema['type']}, got {value!r}"


def repair(arguments: dict[str, Any], schema: dict[str, Any], *, strict: bool = False) -> Repaired:
    properties = schema.get("properties", {})
    required = schema.get("required", [])
    result = Repaired(dict(arguments))
    values = result.arguments
    for name, wanted in properties.items():
        if name not in values:
            similar = [other for other in values if other not in properties and _simple(other) == _simple(name)]
            if len(similar) == 1:
                values[name] = values.pop(similar[0])
                result.notes.append(f"{similar[0]} → {name}")
        if name not in values:
            if name in required:
                result.problems.append(f"{name}: missing")
            continue
        value = values[name]
        if value is None and name not in required:
            del values[name]
            result.notes.append(f"{name}: left out null")
            continue
        if _fits(value, wanted):
            continue
        better = _convert(value, wanted)
        if _fits(better, wanted):
            values[name] = better
            result.notes.append(f"{name}: {value!r} → {better!r}")
        else:
            result.problems.append(f"{name}: {_problem(value, wanted)}")
    result.problems += sorted(f"{name}: unknown argument" for name in values if name not in properties)
    if strict:
        refused = [f"not repaired: {note}" for note in result.notes]
        return Repaired(dict(arguments), [], result.problems + refused)
    return result
