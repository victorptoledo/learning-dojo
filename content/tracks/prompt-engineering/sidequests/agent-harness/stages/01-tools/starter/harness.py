"""An agent harness: tools, the loop, prompt caching, sub-agents and online experiments. See README.md."""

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
    raise NotImplementedError("todo: write validate")


def tool_definitions(tools):
    raise NotImplementedError("todo: write tool_definitions")


def call_tool(tools, call):
    raise NotImplementedError("todo: write call_tool")
