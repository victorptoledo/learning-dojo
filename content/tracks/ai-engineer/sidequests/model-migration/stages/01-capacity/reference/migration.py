"""Moving an AI feature to a new model, safely: capacity, shadow, canary, registry, drift. See README.md."""

import math

BYTES_PER_GB = 1_000_000_000


def weights_gb(params_billion, bits):
    """Memory for the weights alone: parameters × bits / 8, in GB (10^9 bytes), 2 decimals."""
    return round(params_billion * 1e9 * bits / 8 / BYTES_PER_GB, 2)


def kv_cache_gb(layers, kv_heads, head_dim, tokens, batch, bytes_per_value=2):
    """Keys and values for every layer, head and token of every sequence in the batch."""
    return round(
        2
        * layers
        * kv_heads
        * head_dim
        * tokens
        * batch
        * bytes_per_value
        / BYTES_PER_GB,
        2,
    )


def gpus_needed(model, gpu_gb, tokens, batch, bits=16, headroom=0.9):
    """GPUs to hold the weights and the KV cache, using `headroom` of each GPU's memory."""
    total = weights_gb(model["params_billion"], bits) + kv_cache_gb(
        model["layers"], model["kv_heads"], model["head_dim"], tokens, batch
    )
    return math.ceil(round(total / (gpu_gb * headroom), 6))


def max_batch(model, gpus, gpu_gb, tokens, bits=16, headroom=0.9):
    """The largest batch of `tokens`-long sequences that fits; 0 when the weights alone do not fit."""
    free = gpus * gpu_gb * headroom - weights_gb(model["params_billion"], bits)
    per_sequence = (
        2
        * model["layers"]
        * model["kv_heads"]
        * model["head_dim"]
        * tokens
        * 2
        / BYTES_PER_GB
    )
    return max(0, math.floor(round(free / per_sequence, 6)))
