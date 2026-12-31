from dataclasses import dataclass


@dataclass(frozen=True)
class Quote:
    text: str
    source: str | None
    verdict: str


def check(answer: str, sources: dict[str, str]) -> list[Quote]:
    raise NotImplementedError("todo")


def clean(answer: str, sources: dict[str, str]) -> str:
    raise NotImplementedError("todo")
