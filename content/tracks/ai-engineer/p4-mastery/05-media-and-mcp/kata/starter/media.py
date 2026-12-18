"""Images for a multimodal model: sniff, measure, fit, estimate and package. See README.md."""


def sniff(data: bytes) -> str:
    return "image/png"


def dimensions(data: bytes) -> tuple[int, int]:
    raise NotImplementedError


def fit(width: int, height: int, max_edge: int = 1568) -> tuple[int, int]:
    return width, height


def image_tokens(width: int, height: int, max_edge: int = 1568) -> int:
    return width * height // 750


def image_block(data: bytes, max_bytes: int = 5 * 1024 * 1024) -> dict:
    raise NotImplementedError
