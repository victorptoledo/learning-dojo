from dataclasses import MISSING, Field, fields, is_dataclass
from types import NoneType, UnionType
from typing import Any, Literal, Union, get_args, get_origin, get_type_hints

SIMPLE = {str: "string", int: "integer", float: "number", bool: "boolean"}


def _is_required(field: Field[Any]) -> bool:
    return field.default is MISSING and field.default_factory is MISSING


def _optional(hint: Any) -> Any:
    """X for X | None, and None for everything else."""
    if get_origin(hint) not in (Union, UnionType):
        return None
    others = [arg for arg in get_args(hint) if arg is not NoneType]
    return others[0] if len(others) == 1 and len(get_args(hint)) == 2 else None


def _type_schema(name: str, hint: Any) -> dict[str, Any]:
    if hint in SIMPLE:
        return {"type": SIMPLE[hint]}
    if get_origin(hint) is list:
        return {"type": "array", "items": _type_schema(name, get_args(hint)[0])}
    if get_origin(hint) is Literal and all(isinstance(arg, str) for arg in get_args(hint)):
        return {"type": "string", "enum": list(get_args(hint))}
    if (inner := _optional(hint)) is not None:
        return {"anyOf": [_type_schema(name, inner), {"type": "null"}]}
    if is_dataclass(hint) and isinstance(hint, type):
        return schema_of(hint)
    raise TypeError(f"{name}: no schema for {hint}")


def schema_of(cls: type) -> dict[str, Any]:
    hints = get_type_hints(cls)
    properties = {}
    for field in fields(cls):
        properties[field.name] = _type_schema(field.name, hints[field.name])
        if "description" in field.metadata:
            properties[field.name]["description"] = field.metadata["description"]
    return {
        "type": "object",
        "properties": properties,
        "required": [field.name for field in fields(cls) if _is_required(field)],
        "additionalProperties": False,
    }


def _fail(path: str, problem: str) -> ValueError:
    return ValueError(f"{path}: {problem}" if path else problem)


def _value(path: str, hint: Any, value: Any) -> Any:
    if hint in SIMPLE:
        if hint is float and type(value) is int:
            return float(value)
        if type(value) is not hint:
            raise _fail(path, f"expected {SIMPLE[hint]}")
        return value
    if get_origin(hint) is list:
        if not isinstance(value, list):
            raise _fail(path, "expected array")
        return [_value(f"{path}[{i}]", get_args(hint)[0], item) for i, item in enumerate(value)]
    if get_origin(hint) is Literal:
        if value not in get_args(hint):
            raise _fail(path, "expected one of " + ", ".join(get_args(hint)))
        return value
    if (inner := _optional(hint)) is not None:
        return None if value is None else _value(path, inner, value)
    return _object(path, hint, value)


def _object(path: str, cls: type, data: Any) -> Any:
    if not isinstance(data, dict):
        raise _fail(path, "expected object")
    prefix = f"{path}." if path else ""
    hints = get_type_hints(cls)
    for field in fields(cls):
        if _is_required(field) and field.name not in data:
            raise _fail(prefix + field.name, "missing")
    for name in data:
        if name not in hints:
            raise _fail(f"{prefix}{name}", "unknown field")
    return cls(**{f.name: _value(prefix + f.name, hints[f.name], data[f.name]) for f in fields(cls) if f.name in data})


def build[T](cls: type[T], data: Any) -> T:
    return _object("", cls, data)
