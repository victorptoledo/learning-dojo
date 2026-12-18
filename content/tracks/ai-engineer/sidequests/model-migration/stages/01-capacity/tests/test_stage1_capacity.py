"""Stage 1 contract: how much GPU memory an open-weight model needs to serve."""

from migration import gpus_needed, kv_cache_gb, max_batch, weights_gb

SMALL = {"params_billion": 8, "layers": 32, "kv_heads": 8, "head_dim": 128}
LARGE = {"params_billion": 70, "layers": 80, "kv_heads": 8, "head_dim": 128}


def test_weights_scale_with_the_bits():
    assert weights_gb(8, 16) == 16.0
    assert weights_gb(8, 4) == 4.0
    assert weights_gb(70, 8) == 70.0
    assert weights_gb(1.5, 16) == 3.0


def test_the_kv_cache_grows_with_tokens_and_batch():
    assert kv_cache_gb(32, 8, 128, 8192, 1) == 1.07
    assert kv_cache_gb(32, 8, 128, 8192, 16) == 17.18
    assert kv_cache_gb(80, 8, 128, 8192, 32) == 85.9
    assert kv_cache_gb(32, 8, 128, 8192, 1, bytes_per_value=1) == 0.54


def test_gpus_needed():
    assert gpus_needed(SMALL, 80, 8192, 16) == 1
    assert gpus_needed(LARGE, 80, 8192, 32) == 4
    assert gpus_needed(LARGE, 80, 8192, 1, bits=4) == 1
    assert gpus_needed(LARGE, 24, 4096, 1, bits=4) == 2


def test_headroom_leaves_memory_for_the_runtime():
    assert gpus_needed(SMALL, 18, 8192, 1, headroom=1.0) == 1
    assert gpus_needed(SMALL, 18, 8192, 1) == 2


def test_max_batch():
    assert max_batch(SMALL, 1, 24, 8192) == 5
    assert max_batch(LARGE, 2, 80, 8192) == 1
    assert max_batch(LARGE, 4, 80, 8192, bits=4) == 94


def test_no_batch_when_the_weights_do_not_fit():
    assert max_batch(LARGE, 1, 80, 8192) == 0
