"""An agent harness: context just in time, the loop, prompt caching, sub-agents and failures in production. See README.md."""

import json
import math

TYPES = {
    "string": str,
    "integer": int,
    "number": (int, float),
    "boolean": bool,
    "array": list,
    "object": dict,
}


def estimate_tokens(text):
    return math.ceil(len(text) / 4)


class Tool:
    def __init__(self, name, description, parameters, fn):
        self.name = name
        self.description = description
        self.parameters = parameters
        self.fn = fn


def validate(schema, value, path="$"):
    """Errors as "path: message" strings; an empty list means the value fits the schema."""
    kind = schema.get("type")
    if kind is not None:
        expected = TYPES[kind]
        wrong = not isinstance(value, expected) or (
            isinstance(value, bool) and kind in ("integer", "number")
        )
        if wrong:
            return [f"{path}: expected {kind}"]
    errors = []
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: must be one of {', '.join(map(str, schema['enum']))}")
    if "minimum" in schema and value < schema["minimum"]:
        errors.append(f"{path}: must be at least {schema['minimum']}")
    if "maximum" in schema and value > schema["maximum"]:
        errors.append(f"{path}: must be at most {schema['maximum']}")
    if kind == "array" and "items" in schema:
        for i, item in enumerate(value):
            errors += validate(schema["items"], item, f"{path}[{i}]")
    if kind == "object":
        properties = schema.get("properties", {})
        for name in schema.get("required", []):
            if name not in value:
                errors.append(f"{path}.{name}: required")
        for name, item in value.items():
            if name in properties:
                errors += validate(properties[name], item, f"{path}.{name}")
            elif schema.get("additionalProperties") is False:
                errors.append(f"{path}.{name}: not allowed")
    return errors


def tool_definitions(tools):
    return [
        {"name": t.name, "description": t.description, "input_schema": t.parameters}
        for t in sorted(tools, key=lambda t: t.name)
    ]


def call_tool(tools, call):
    by_name = {t.name: t for t in tools}

    def result(content, is_error):
        return {
            "type": "tool_result",
            "tool_use_id": call["id"],
            "content": content,
            "is_error": is_error,
        }

    tool = by_name.get(call["name"])
    if tool is None:
        return result(
            f"unknown tool {call['name']!r}; available: {', '.join(sorted(by_name))}",
            True,
        )
    errors = validate(tool.parameters, call["input"])
    if errors:
        return result("invalid input: " + "; ".join(errors), True)
    try:
        output = tool.fn(**call["input"])
    except Exception as exc:  # noqa: BLE001 - the model must see any tool failure
        return result(f"error: {exc}", True)
    return result(
        output if isinstance(output, str) else json.dumps(output, sort_keys=True), False
    )


# Stage 1: context just in time.


def workspace_tools(files, max_tokens=200):
    raise NotImplementedError("todo: write workspace_tools")
