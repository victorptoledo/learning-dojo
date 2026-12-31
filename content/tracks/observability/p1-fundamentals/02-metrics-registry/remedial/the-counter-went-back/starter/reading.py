Sample = tuple[float, float]


def increase(samples: list[Sample], start: float, end: float) -> float | None:
    raise NotImplementedError("todo")


def rate(samples: list[Sample], start: float, end: float) -> float | None:
    raise NotImplementedError("todo")


def total_rate(series: list[list[Sample]], start: float, end: float) -> float:
    raise NotImplementedError("todo")


def quantile(q: float, buckets: dict[float, float]) -> float | None:
    raise NotImplementedError("todo")
