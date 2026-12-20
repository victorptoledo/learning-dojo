"""An agent harness: context just in time, the loop, prompt caching, sub-agents and failures in production. See README.md."""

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


# Stage 1: context just in time.


def _fit(lines, max_tokens, more):
    """As many lines as fit in max_tokens, then a marker built by more(n) for the n left out."""
    kept, used = [], 0
    for i, line in enumerate(lines):
        cost = estimate_tokens(line + "\n")
        if used + cost > max_tokens:
            return "\n".join(kept + [more(len(lines) - i, i)])
        kept.append(line)
        used += cost
    return "\n".join(kept)


def workspace_tools(files, max_tokens=200):
    """Three tools that let a model open what it needs instead of reading everything up front."""

    def list_files(prefix=""):
        paths = sorted(p for p in files if p.startswith(prefix))
        if not paths:
            return f"no files under {prefix!r}"
        return _fit(paths, max_tokens, lambda n, i: f"... {n} more (narrow the prefix)")

    def search(pattern, prefix=""):
        try:
            regex = re.compile(pattern)
        except re.error as e:
            raise ValueError(f"bad pattern: {e}") from None
        hits = [
            f"{path}:{number}: {line.strip()}"
            for path in sorted(p for p in files if p.startswith(prefix))
            for number, line in enumerate(files[path].splitlines(), start=1)
            if regex.search(line)
        ]
        if not hits:
            return "no matches"
        return _fit(hits, max_tokens, lambda n, i: f"... {n} more matches (narrow the pattern or the prefix)")

    def read_lines(path, start=1, count=40):
        if path not in files:
            raise ValueError(f"no file {path!r}; use list_files")
        lines = files[path].splitlines()
        if not 1 <= start <= max(len(lines), 1):
            raise ValueError(f"{path} has {len(lines)} lines")
        window = [f"{n}| {text}" for n, text in enumerate(lines[start - 1 : start - 1 + count], start=start)]
        return _fit(window, max_tokens, lambda n, i: f"... continue with start={start + i}")

    string = {"type": "string"}
    return [
        Tool("list_files", "List file paths, optionally under a prefix.",
             {"type": "object", "properties": {"prefix": string}, "additionalProperties": False}, list_files),
        Tool("search", "Find lines matching a regular expression; answers path:line: text.",
             {"type": "object", "properties": {"pattern": string, "prefix": string}, "required": ["pattern"],
              "additionalProperties": False}, search),
        Tool("read_lines", "Read numbered lines of one file.",
             {"type": "object",
              "properties": {"path": string, "start": {"type": "integer", "minimum": 1},
                             "count": {"type": "integer", "minimum": 1, "maximum": 200}},
              "required": ["path"], "additionalProperties": False}, read_lines),
    ]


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


REFUSAL = re.compile(r"\b(I can(?:no|')t help|I(?:'m| am) unable to|I won't be able to)\b", re.I)


def failure_modes(record):
    modes = []
    if record.get("stop_reason") == "max_tokens":
        modes.append("truncation")
    if record.get("stop_reason") == "refusal" or REFUSAL.search(record.get("output", "")):
        modes.append("refusal")
    if record.get("parse_ok") is False:
        modes.append("format")
    calls = record.get("tool_calls", [])
    if calls and record.get("tool_errors", 0) * 2 >= len(calls):
        modes.append("tool errors")
    seen = {}
    for call in calls:
        key = json.dumps(call, sort_keys=True)
        seen[key] = seen.get(key, 0) + 1
    if any(count >= 3 for count in seen.values()):
        modes.append("loop")
    if record.get("stop_reason") == "end_turn" and not record.get("output", "").strip():
        modes.append("empty")
    return modes


def failure_rates(records):
    by_version = {}
    for record in records:
        by_version.setdefault(record["version"], []).append(record)
    report = {}
    for version in sorted(by_version):
        runs = by_version[version]
        counts = {}
        for record in runs:
            for mode in failure_modes(record):
                counts[mode] = counts.get(mode, 0) + 1
        report[version] = {"runs": len(runs), **{m: round(c / len(runs), 3) for m, c in sorted(counts.items())}}
    return report


class Fallbacks:
    """Steps tried in order until one gives a valid answer, each behind its own circuit breaker."""

    def __init__(self, steps, validate_answer, degraded, threshold=3, cooldown=30.0, now=None):
        self.steps = steps
        self.validate_answer = validate_answer
        self.degraded = degraded
        self.threshold = threshold
        self.cooldown = cooldown
        self.now = now
        self.failures = {name: 0 for name, _ in steps}
        self.opened_at = {}

    def _open(self, name):
        opened = self.opened_at.get(name)
        if opened is None:
            return False
        if self.now() - opened >= self.cooldown:
            del self.opened_at[name]
            self.failures[name] = self.threshold - 1
            return False
        return True

    def _failed(self, name):
        self.failures[name] += 1
        if self.failures[name] >= self.threshold:
            self.opened_at[name] = self.now()

    def run(self, request):
        path, errors = [], []
        for name, step in self.steps:
            if self._open(name):
                path.append(f"{name}: circuit open")
                continue
            try:
                answer = step(request, errors)
            except Exception as e:
                self._failed(name)
                path.append(f"{name}: error ({e})")
                continue
            errors = self.validate_answer(answer)
            if errors:
                self._failed(name)
                path.append(f"{name}: invalid ({'; '.join(errors)})")
                continue
            self.failures[name] = 0
            path.append(f"{name}: ok")
            return answer, path
        path.append("degraded")
        return self.degraded, path
