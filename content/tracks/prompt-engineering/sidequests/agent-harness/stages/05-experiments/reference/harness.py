"""An agent harness: tools, the loop, prompt caching, sub-agents and online experiments. See README.md."""

import json
import math
import re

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


VOLATILE = [
    ("timestamp", r"\b\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2})?"),
    ("uuid", r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b"),
    ("request id", r"\b(?:request|trace|session)[ _-]?id\s*[:=]\s*[\w-]+"),
]


def cache_busters(text):
    """Volatile values that change the prompt prefix on every request, in order of position."""
    found = []
    for kind, pattern in VOLATILE:
        found += [
            (m.start(), kind, m.group(0))
            for m in re.finditer(pattern, text, re.IGNORECASE)
        ]
    return [(kind, value) for _, kind, value in sorted(found)]


def blocks(request):
    """The request as cacheable blocks, in the order the API reads them: tools, system, messages."""
    out = [json.dumps(t, sort_keys=True) for t in request["tools"]]
    out.append(json.dumps(request["system"]))
    out += [json.dumps(m, sort_keys=True) for m in request["messages"]]
    return out


def simulate_cache(requests, min_tokens=1024):
    """Per request: tokens read from cache, written to it, and not cached. The prefix is all but the last message."""
    cached, report = [], []
    for request in requests:
        parts = blocks(request)
        sizes = [estimate_tokens(p) for p in parts]
        prefix, prefix_tokens = parts[:-1], sum(sizes[:-1])
        if prefix_tokens < min_tokens:
            report.append({"read": 0, "write": 0, "uncached": sum(sizes)})
            continue
        best = 0
        for earlier in cached:
            shared = 0
            for a, b in zip(prefix, earlier, strict=False):
                if a != b:
                    break
                shared += 1
            best = max(best, shared)
        read = sum(sizes[:best]) if sum(sizes[:best]) >= min_tokens else 0
        report.append(
            {"read": read, "write": prefix_tokens - read, "uncached": sizes[-1]}
        )
        cached.append(prefix)
    return report


def cost(report, price_per_mtok):
    """Dollars for the input tokens of a simulated run: reads at 0.1x, writes at 1.25x, the rest at 1x."""
    total = sum(r["read"] * 0.1 + r["write"] * 1.25 + r["uncached"] for r in report)
    return round(total * price_per_mtok / 1_000_000, 6)


def brief(task, context, constraints, output):
    """A self-contained brief for a sub-agent: it knows nothing but what this says."""
    lines = [
        f"<task>\n{task}\n</task>",
        "<context>\n" + "\n".join(f"- {c}" for c in context) + "\n</context>",
    ]
    if constraints:
        lines.append(
            "<constraints>\n"
            + "\n".join(f"- {c}" for c in constraints)
            + "\n</constraints>"
        )
    lines.append(f"<output>\n{output}\n</output>")
    return "\n\n".join(lines)


def summarize(text, max_tokens):
    if estimate_tokens(text) <= max_tokens:
        return text
    return text[: max_tokens * 4 - 1].rstrip() + "…"


def delegate(run_sub, tasks, summary_tokens=200):
    """Runs each task in its own sub-agent; only short summaries come back to the orchestrator."""
    results, total = [], 0
    for task in tasks:
        outcome = run_sub(task)
        used = outcome["usage"]["input_tokens"] + outcome["usage"]["output_tokens"]
        total += used
        results.append(
            {
                "task": task,
                "summary": summarize(outcome["text"], summary_tokens),
                "tokens": used,
            }
        )
    return {
        "results": results,
        "context_tokens": sum(estimate_tokens(r["summary"]) for r in results),
        "total_tokens": total,
    }


Z_95 = 1.959964
Z_POWER_80 = 0.841621


def wilson_interval(successes, n, z=Z_95):
    if n == 0:
        return (0.0, 1.0)
    p = successes / n
    centre = p + z * z / (2 * n)
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    denominator = 1 + z * z / n
    return (
        round((centre - margin) / denominator, 4),
        round((centre + margin) / denominator, 4),
    )


def two_proportion_test(success_a, n_a, success_b, n_b):
    """(z, two-sided p-value) for the difference B − A, with the pooled standard error."""
    pooled = (success_a + success_b) / (n_a + n_b)
    se = math.sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))
    if se == 0:
        return (0.0, 1.0)
    z = (success_b / n_b - success_a / n_a) / se
    return (round(z, 3), round(math.erfc(abs(z) / math.sqrt(2)), 4))


def sample_size(baseline, lift):
    """Users per arm to detect an absolute `lift` over `baseline` at 5% significance and 80% power."""
    p1, p2 = baseline, baseline + lift
    variance = p1 * (1 - p1) + p2 * (1 - p2)
    return math.ceil((Z_95 + Z_POWER_80) ** 2 * variance / lift**2)


def decide(success_a, n_a, success_b, n_b, minimum_n, alpha=0.05):
    if min(n_a, n_b) < minimum_n:
        return "keep testing"
    z, p = two_proportion_test(success_a, n_a, success_b, n_b)
    if p >= alpha:
        return "keep testing"
    return "ship" if z > 0 else "roll back"
