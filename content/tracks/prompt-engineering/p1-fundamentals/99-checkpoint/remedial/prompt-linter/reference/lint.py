import re
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass

VAGUE = ("good", "nice", "appropriate", "properly", "etc", "some", "as needed")
OPPOSITES = (("short", "detailed"), ("brief", "detailed"), ("formal", "casual"), ("always", "never"))


@dataclass(frozen=True, order=True)
class Finding:
    line: int
    rule: str
    text: str


def _words(*words: str) -> re.Pattern[str]:
    return re.compile(rf"\b(?:{'|'.join(map(re.escape, words))})\b", re.IGNORECASE)


BULLET = re.compile(r"\s*(?:[-*]\s+|\d+\.\s+)?")
ONLY_NO = re.compile(r"(?:do not|don't|never|avoid)\b", re.IGNORECASE)
INSTEAD = re.compile(r"\b(?:instead|but|only)\b|[;:]", re.IGNORECASE)
TAG = re.compile(r"<(/?)([a-z0-9_-]+)>")
SIMPLE = {
    "vague": _words(*VAGUE),
    "shouting": re.compile(r"\b[A-Z]{4,}(?:\s+[A-Z]{4,})+\b"),
    "placeholder": re.compile(r"\bTODO\b|\bXXX\b|\{\{[^{}]*\}\}|(?i:<insert\b[^>]*>|\[insert\b[^\]]*\])"),
}


def _outside_examples(lines: list[str]) -> list[tuple[int, str]]:
    result = []
    inside = False
    for number, line in enumerate(lines, start=1):
        inside = inside or "<example>" in line
        if not inside:
            result.append((number, line))
        if "</example>" in line:
            inside = False
    return result


def _only_no(line: str) -> str | None:
    text = line[BULLET.match(line).end() :]  # type: ignore[union-attr]
    match = ONLY_NO.match(text)
    return match.group() if match and not INSTEAD.search(text) else None


def _open_tags(lines: list[str]) -> Iterator[Finding]:
    opened: defaultdict[str, list[Finding]] = defaultdict(list)
    for number, line in enumerate(lines, start=1):
        for tag in TAG.finditer(line):
            finding = Finding(number, "open-tag", tag.group())
            if not tag[1]:
                opened[tag[2]].append(finding)
            elif opened[tag[2]]:
                opened[tag[2]].pop()
            else:
                yield finding
    for findings in opened.values():
        yield from findings


def _contradictions(lines: list[tuple[int, str]]) -> Iterator[Finding]:
    for pair in OPPOSITES:
        first = [next((n for n, line in lines if _words(word).search(line)), None) for word in pair]
        if None not in first:
            yield Finding(max(n for n in first if n is not None), "contradiction", " and ".join(pair))


def lint(prompt: str) -> list[Finding]:
    lines = prompt.split("\n")
    checked = _outside_examples(lines)
    findings = [
        Finding(number, rule, match.group())
        for number, line in checked
        for rule, pattern in SIMPLE.items()
        if (match := pattern.search(line))
    ]
    findings += [Finding(number, "only-no", text) for number, line in checked if (text := _only_no(line))]
    findings += [*_open_tags(lines), *_contradictions(checked)]
    # One finding for each rule in a line: the sort keeps the order of the places.
    first: dict[tuple[int, str], Finding] = {}
    for finding in findings:
        first.setdefault((finding.line, finding.rule), finding)
    return sorted(first.values(), key=lambda finding: (finding.line, finding.rule))
