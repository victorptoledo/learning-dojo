import re
from collections.abc import Iterator
from dataclasses import dataclass

QUOTE = re.compile(r'(?:"([^"]*)"|“([^”]*)”)(?:\s*\[([^\]]*)\])?')
GAP = re.compile(r"\.\.\.|…")
MIN_WORDS = 3


@dataclass(frozen=True)
class Quote:
    text: str
    source: str | None
    verdict: str


def _normal(text: str) -> str:
    return " ".join(text.casefold().replace("’", "'").split())


def _is_in(quote: str, source: str) -> bool:
    text = _normal(quote)
    if text.endswith((".", ",")) and not text.endswith("..."):
        text = text[:-1]
    parts = [re.escape(part.strip()) for part in GAP.split(text) if part.strip()]
    pattern = r"(?<!\w)" + r"(?!\w).*?(?<!\w)".join(parts) + r"(?!\w)"
    return re.search(pattern, _normal(source)) is not None


def _verdict(text: str, source: str | None, sources: dict[str, str]) -> str:
    if source is None:
        return "no source"
    if source not in sources:
        return "unknown source"
    if _is_in(text, sources[source]):
        return "ok"
    return "wrong source" if any(_is_in(text, other) for other in sources.values()) else "not found"


def _quotes(answer: str, sources: dict[str, str]) -> Iterator[tuple[re.Match[str], Quote]]:
    for match in QUOTE.finditer(answer):
        text = match[1] if match[1] is not None else match[2]
        if len(GAP.sub(" ", text).split()) >= MIN_WORDS:
            source = match[3]
            yield match, Quote(text, source, _verdict(text, source, sources))


def check(answer: str, sources: dict[str, str]) -> list[Quote]:
    return [quote for _, quote in _quotes(answer, sources)]


def clean(answer: str, sources: dict[str, str]) -> str:
    result, end = [], 0
    for match, quote in _quotes(answer, sources):
        if quote.verdict != "ok":
            result += [answer[end : match.start()], "[quote removed]"]
            end = match.end()
    return "".join(result) + answer[end:]
