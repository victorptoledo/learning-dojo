import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass

PARAGRAPH_END = re.compile(r"\n[ \t]*(?:\n[ \t]*)+")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


class NotShorter(Exception):
    pass


@dataclass(frozen=True)
class Result:
    text: str
    calls: int
    levels: int


def _size(text: str) -> int:
    return len(text.split())


def _fill(pieces: Iterable[str], joint: str, limit: int, too_large: Callable[[str], list[str]]) -> list[str]:
    """Puts pieces together as long as they fit. A piece that is too large alone is cut."""
    result: list[str] = []
    current: list[str] = []
    size = 0
    for piece in pieces:
        if current and size + _size(piece) > limit:
            result.append(joint.join(current))
            current, size = [], 0
        if _size(piece) > limit:
            result += too_large(piece)
        else:
            current.append(piece)
            size += _size(piece)
    if current:
        result.append(joint.join(current))
    return result


def parts(text: str, limit: int) -> list[str]:
    if limit < 1:
        raise ValueError(f"limit {limit}")

    def cut_sentence(sentence: str) -> list[str]:
        words = sentence.split()
        return [" ".join(words[i : i + limit]) for i in range(0, len(words), limit)]

    def cut_paragraph(paragraph: str) -> list[str]:
        return _fill(SENTENCE_END.split(paragraph), " ", limit, cut_sentence)

    paragraphs = [paragraph.strip() for paragraph in PARAGRAPH_END.split(text) if paragraph.strip()]
    return _fill(paragraphs, "\n\n", limit, cut_paragraph)


def summarize(text: str, model: Callable[[str], str], limit: int) -> Result:
    if limit < 1:
        raise ValueError(f"limit {limit}")
    if not text.strip():
        return Result("", 0, 0)
    calls = 0
    levels = 1
    while _size(text) > limit:
        pieces = parts(text, limit)
        shorter = "\n\n".join(model(piece) for piece in pieces)
        calls += len(pieces)
        levels += 1
        if _size(shorter) >= _size(text):
            raise NotShorter(f"{_size(text)} words became {_size(shorter)}")
        text = shorter
    return Result(model(text), calls + 1, levels)
