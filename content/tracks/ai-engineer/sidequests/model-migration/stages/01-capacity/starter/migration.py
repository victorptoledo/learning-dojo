"""Moving an AI feature to a new model, safely: capacity, shadow, canary, registry, drift. See README.md."""


def weights_gb(params_billion, bits):
    raise NotImplementedError("todo: write weights_gb")


def kv_cache_gb(layers, kv_heads, head_dim, tokens, batch, bytes_per_value=2):
    raise NotImplementedError("todo: write kv_cache_gb")


def gpus_needed(model, gpu_gb, tokens, batch, bits=16, headroom=0.9):
    raise NotImplementedError("todo: write gpus_needed")


def max_batch(model, gpus, gpu_gb, tokens, bits=16, headroom=0.9):
    raise NotImplementedError("todo: write max_batch")
