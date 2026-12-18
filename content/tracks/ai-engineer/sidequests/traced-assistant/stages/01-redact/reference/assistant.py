"""A support assistant you can run in production: PII, grounding, budgets and traces. See README.md."""

import re

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
DIGITS = re.compile(r"\+?\d(?:[ -]?\d)+")
PLACEHOLDER = re.compile(r"<(EMAIL|CARD|PHONE)_(\d+)>")


def luhn_ok(digits):
    """True when the string of digits passes the Luhn check."""
    if not digits.isdigit():
        return False
    total = 0
    for i, ch in enumerate(reversed(digits)):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def _kind_of_number(raw):
    digits = re.sub(r"\D", "", raw)
    if 13 <= len(digits) <= 19 and not raw.startswith("+") and luhn_ok(digits):
        return "CARD", digits
    if 9 <= len(digits) <= 15:
        return "PHONE", ("+" if raw.startswith("+") else "") + digits
    return None, None


def redact(text):
    """The text with emails, card numbers and phone numbers replaced, and the mapping back."""
    mapping, by_value, counters = {}, {}, {}

    def placeholder(kind, key, original):
        if (kind, key) not in by_value:
            counters[kind] = counters.get(kind, 0) + 1
            name = f"<{kind}_{counters[kind]}>"
            by_value[(kind, key)] = name
            mapping[name] = original
        return by_value[(kind, key)]

    text = EMAIL.sub(
        lambda m: placeholder("EMAIL", m.group(0).lower(), m.group(0)), text
    )

    def number(m):
        kind, key = _kind_of_number(m.group(0))
        return placeholder(kind, key, m.group(0)) if kind else m.group(0)

    return DIGITS.sub(number, text), mapping


def restore(text, mapping):
    """Puts the originals back; placeholders that are not in the mapping stay as they are."""
    return PLACEHOLDER.sub(lambda m: mapping.get(m.group(0), m.group(0)), text)
