import base64

import pytest
from images import gif, jpeg, png, webp

from media import dimensions, fit, image_block, image_tokens, sniff


def test_sniff_by_magic_bytes_not_by_name():
    assert sniff(png(1, 1)) == "image/png"
    assert sniff(jpeg(1, 1)) == "image/jpeg"
    assert sniff(gif(1, 1)) == "image/gif"
    assert sniff(webp(1, 1)) == "image/webp"
    for bad in [b"", b"%PDF-1.7", b"RIFF\x00\x00\x00\x00WAVE", b"GIF90a"]:
        with pytest.raises(ValueError):
            sniff(bad)


def test_dimensions_of_each_format():
    assert dimensions(png(1920, 1080)) == (1920, 1080)
    assert dimensions(gif(320, 200)) == (320, 200)
    assert dimensions(jpeg(4032, 3024)) == (4032, 3024)
    assert dimensions(jpeg(640, 480, sof=0xC2)) == (640, 480)
    assert dimensions(webp(70000, 3)) == (70000, 3)


def test_broken_headers_raise_value_error():
    with pytest.raises(ValueError):
        dimensions(png(10, 10)[:20])
    with pytest.raises(ValueError):
        dimensions(b"\xff\xd8\xff\xe0\x00\x10JFIF")


def test_fit_scales_the_long_edge_down_keeping_the_aspect_ratio():
    assert fit(1000, 800) == (1000, 800)
    assert fit(1568, 1568) == (1568, 1568)
    assert fit(4032, 3024) == (1568, 1176)
    assert fit(1080, 1920) == (882, 1568)
    assert fit(10000, 3) == (1568, 1)
    assert fit(3000, 1000, max_edge=1000) == (1000, 333)


def test_tokens_count_28_pixel_patches_after_fitting():
    assert image_tokens(28, 28) == 1
    assert image_tokens(29, 28) == 2
    assert image_tokens(1000, 800) == 36 * 29
    assert image_tokens(4032, 3024) == 56 * 42


def test_image_block_is_base64_with_the_sniffed_type():
    data = jpeg(10, 10)
    block = image_block(data)
    assert block == {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(data).decode()}}
    with pytest.raises(ValueError):
        image_block(png(1, 1) + b"\x00" * 100, max_bytes=100)
