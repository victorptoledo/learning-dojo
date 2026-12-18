"""Answer questions over a long document: chunk, extract, merge with citations, and judge. See README.md."""

import json
import math
import re

EXTRACT_INSTRUCTIONS = (
    "List the facts in the document above that help answer the question. "
    'Reply with JSON only: {"facts": [{"claim": "...", "quote": "..."}]}, '
    "where quote is copied word for word from the document. "
    'If nothing helps, reply {"facts": []}.'
)


def estimate_tokens(text):
    return math.ceil(len(text) / 4)


def paragraphs(text):
    """(start, end) spans of the paragraphs: text between blank lines, without surrounding whitespace."""
    spans, pos = [], 0
    for m in re.finditer(r"\n[ \t]*\n\s*", text):
        spans.append((pos, m.start()))
        pos = m.end()
    spans.append((pos, len(text)))
    out = []
    for start, end in spans:
        segment = text[start:end]
        if segment.strip():
            lead = len(segment) - len(segment.lstrip())
            out.append((start + lead, start + len(segment.rstrip())))
    return out


def pieces(text, max_tokens):
    """Paragraph spans, with a paragraph longer than the budget cut at whitespace (or anywhere if it has none)."""
    limit = max_tokens * 4
    out = []
    for start, end in paragraphs(text):
        while end - start > limit:
            cut = text.rfind(" ", start + 1, start + limit + 1)
            cut = cut if cut > start else start + limit
            out.append((start, cut))
            start = cut
            while start < end and text[start].isspace():
                start += 1
        out.append((start, end))
    return out


def chunk(text, max_tokens=500, overlap=1):
    if max_tokens < 1 or overlap < 0:
        raise ValueError("max_tokens must be positive and overlap not negative")

    def fits(group):
        return estimate_tokens(text[group[0][0] : group[-1][1]]) <= max_tokens

    chunks, current = [], []
    for piece in pieces(text, max_tokens):
        if current and not fits([*current, piece]):
            chunks.append(current)
            current = current[len(current) - overlap :] if overlap else []
            while current and not fits([*current, piece]):
                current = current[1:]
        current.append(piece)
    if current:
        chunks.append(current)
    return [
        {
            "index": i,
            "start": group[0][0],
            "end": group[-1][1],
            "text": text[group[0][0] : group[-1][1]],
        }
        for i, group in enumerate(chunks)
    ]


def extraction_prompt(part, question):
    return (
        f'<document index="{part["index"]}" start="{part["start"]}">\n{part["text"]}\n</document>\n\n'
        f"<question>\n{question}\n</question>\n\n{EXTRACT_INSTRUCTIONS}"
    )


def _balanced_objects(text):
    """Every top-level {...} span, skipping braces inside strings."""
    depth, start, in_string, escape = 0, None, False, False
    for i, ch in enumerate(text):
        if in_string:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_string = False
        elif ch == '"' and depth:
            in_string = True
        elif ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}" and depth:
            depth -= 1
            if depth == 0:
                yield text[start : i + 1]


def parse_json_reply(reply):
    """The first JSON object in a reply: inside a ```json fence first, else anywhere."""
    candidates = [
        m.group(1)
        for m in re.finditer(r"```(?:json)?[ \t]*\n(.*?)```", reply, re.DOTALL)
    ]
    candidates += list(_balanced_objects(reply))
    for candidate in candidates:
        try:
            value = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            return value
    raise ValueError("no JSON object in the reply")


def _squash(text):
    return " ".join(text.split())


def validate_facts(obj, part):
    facts = obj.get("facts")
    if not isinstance(facts, list):
        raise ValueError("facts must be a list")  # noqa: TRY004 - a bad model reply is bad data
    kept, rejected = [], []
    for i, fact in enumerate(facts):
        ok = isinstance(fact, dict) and all(
            isinstance(fact.get(k), str) and fact[k].strip() for k in ("claim", "quote")
        )
        if not ok:
            rejected.append((i, "shape"))
        elif _squash(fact["quote"]) not in _squash(part["text"]):
            rejected.append((i, "quote not found"))
        else:
            kept.append(
                {
                    "claim": fact["claim"].strip(),
                    "quote": fact["quote"].strip(),
                    "chunk": part["index"],
                }
            )
    return kept, rejected
