"""Images for a multimodal model: sniff, measure, fit, estimate and package. See README.md."""

import base64
import math
import struct


def sniff(data: bytes) -> str:
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    raise ValueError("not a supported image")


def dimensions(data: bytes) -> tuple[int, int]:
    kind = sniff(data)
    if kind == "image/png":
        if len(data) < 24 or data[12:16] != b"IHDR":
            raise ValueError("truncated PNG")
        return struct.unpack(">II", data[16:24])
    if kind == "image/gif":
        if len(data) < 10:
            raise ValueError("truncated GIF")
        return struct.unpack("<HH", data[6:10])
    if kind == "image/webp":
        if len(data) < 30 or data[12:16] != b"VP8X":
            raise ValueError("only extended (VP8X) WebP is supported")
        width = int.from_bytes(data[24:27], "little") + 1
        height = int.from_bytes(data[27:30], "little") + 1
        return width, height
    # JPEG: walk the segments until a start-of-frame marker.
    offset = 2
    while offset + 4 <= len(data):
        if data[offset] != 0xFF:
            raise ValueError("corrupt JPEG")
        marker = data[offset + 1]
        if marker == 0xFF:
            offset += 1
            continue
        length = struct.unpack(">H", data[offset + 2:offset + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            if offset + 9 > len(data):
                break
            height, width = struct.unpack(">HH", data[offset + 5:offset + 9])
            return width, height
        offset += 2 + length
    raise ValueError("JPEG without a frame header")


def fit(width: int, height: int, max_edge: int = 1568) -> tuple[int, int]:
    long_edge = max(width, height)
    if long_edge <= max_edge:
        return width, height
    # Integer arithmetic: floats would turn 1176 into 1175.9999...
    return max(1, width * max_edge // long_edge), max(1, height * max_edge // long_edge)


def image_tokens(width: int, height: int, max_edge: int = 1568) -> int:
    w, h = fit(width, height, max_edge)
    return math.ceil(w / 28) * math.ceil(h / 28)


def image_block(data: bytes, max_bytes: int = 5 * 1024 * 1024) -> dict:
    if len(data) > max_bytes:
        raise ValueError(f"image is {len(data)} bytes, more than {max_bytes}")
    return {
        "type": "image",
        "source": {"type": "base64", "media_type": sniff(data), "data": base64.b64encode(data).decode("ascii")},
    }
