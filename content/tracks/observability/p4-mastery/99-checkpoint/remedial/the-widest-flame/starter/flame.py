from dataclasses import dataclass

Profile = dict[tuple[str, ...], int]


@dataclass(frozen=True)
class Cost:
    own: float
    total: float


def read(text: str) -> Profile:
    raise NotImplementedError("todo")


def functions(profile: Profile) -> dict[str, Cost]:
    raise NotImplementedError("todo")


def hottest(profile: Profile) -> list[str]:
    raise NotImplementedError("todo")


def slower(before: Profile, after: Profile, limit: float = 0.02) -> list[tuple[str, float]]:
    raise NotImplementedError("todo")
