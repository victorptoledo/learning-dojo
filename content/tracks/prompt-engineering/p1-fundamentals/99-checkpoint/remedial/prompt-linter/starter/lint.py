from dataclasses import dataclass

VAGUE = ("good", "nice", "appropriate", "properly", "etc", "some", "as needed")
OPPOSITES = (("short", "detailed"), ("brief", "detailed"), ("formal", "casual"), ("always", "never"))


@dataclass(frozen=True, order=True)
class Finding:
    line: int
    rule: str
    text: str


def lint(prompt: str) -> list[Finding]:
    raise NotImplementedError("todo")
