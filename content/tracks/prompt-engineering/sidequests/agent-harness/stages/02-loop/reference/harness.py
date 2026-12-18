"""An agent harness: tools, the loop, prompt caching, sub-agents and online experiments. See README.md."""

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


def run_agent(model, system, user, tools, max_steps=8, budget=None):
    """The agent loop: call the model, run the tools it asks for, repeat until it answers."""
    messages = [{"role": "user", "content": [{"type": "text", "text": user}]}]
    usage = {"input_tokens": 0, "output_tokens": 0}
    recent = []
    steps = 0
    stop = "max_steps"
    while steps < max_steps:
        steps += 1
        response = model(
            {
                "system": system,
                "tools": tool_definitions(tools),
                "messages": list(messages),
            }
        )
        for key in usage:
            usage[key] += response["usage"][key]
        messages.append({"role": "assistant", "content": response["content"]})
        calls = [block for block in response["content"] if block["type"] == "tool_use"]
        if not calls:
            stop = "end_turn"
            break
        messages.append(
            {"role": "user", "content": [call_tool(tools, call) for call in calls]}
        )
        if (
            budget is not None
            and usage["input_tokens"] + usage["output_tokens"] > budget
        ):
            stop = "budget"
            break
        signature = json.dumps([[c["name"], c["input"]] for c in calls], sort_keys=True)
        recent = [*recent[-2:], signature]
        if len(recent) == 3 and len(set(recent)) == 1:
            stop = "loop"
            break
    text = "".join(
        block["text"]
        for block in messages[-1]["content"]
        if messages[-1]["role"] == "assistant" and block["type"] == "text"
    )
    return {
        "text": text,
        "stop": stop,
        "steps": steps,
        "messages": messages,
        "usage": usage,
    }
