import math

TILE = 28
MAX_EDGE = 1568
MAX_TOKENS = 1568


def tokens(width: int, height: int) -> int:
    if width < 1 or height < 1:
        raise ValueError(f"no picture has {width} x {height} pixels")
    return math.ceil(width / TILE) * math.ceil(height / TILE)


def fit(width: int, height: int) -> tuple[int, int]:
    tokens(width, height)
    longer, shorter = max(width, height), min(width, height)
    for new_longer in range(min(longer, MAX_EDGE), 0, -1):
        new_shorter = max(1, round(shorter * new_longer / longer))
        if tokens(new_longer, new_shorter) <= MAX_TOKENS:
            return (new_longer, new_shorter) if width >= height else (new_shorter, new_longer)
    raise AssertionError("one pixel always fits")


def strips(width: int, height: int, overlap: int = 56) -> list[tuple[int, int, int, int]]:
    columns = tokens(width, height) // math.ceil(height / TILE)
    if width > MAX_EDGE:
        raise ValueError(f"{width} pixels are too wide")
    piece = min(MAX_EDGE, MAX_TOKENS // columns * TILE)
    boxes = []
    top = 0
    while True:
        bottom = min(top + piece, height)
        boxes.append((0, top, width, bottom))
        if bottom == height:
            return boxes
        top = bottom - overlap


def price(sizes: list[tuple[int, int]], dollars_per_million: float) -> float:
    return sum(tokens(*fit(*size)) for size in sizes) * dollars_per_million / 1_000_000
