Write the memory arithmetic of serving a model. GB here are 10^9 bytes.

A **model** is a dict: `{"params_billion": 8, "layers": 32, "kv_heads": 8, "head_dim": 128}`.

| Name | Does |
| --- | --- |
| `weights_gb(params_billion, bits)` | parameters × bits / 8 bytes, in GB, rounded to 2 decimals: 8B at 16 bits is 16.0, at 4 bits 4.0 |
| `kv_cache_gb(layers, kv_heads, head_dim, tokens, batch, bytes_per_value=2)` | 2 (a key and a value) × layers × kv_heads × head_dim × tokens × batch × bytes, in GB, 2 decimals |
| `gpus_needed(model, gpu_gb, tokens, batch, bits=16, headroom=0.9)` | the weights plus the KV cache for `batch` sequences of `tokens` tokens, divided by the usable memory of one GPU (`gpu_gb × headroom`), rounded **up** |
| `max_batch(model, gpus, gpu_gb, tokens, bits=16, headroom=0.9)` | how many sequences of `tokens` fit in what the GPUs have left after the weights, rounded **down**; 0 when the weights alone do not fit |

The KV cache is per token and per sequence: long contexts and big batches, not the weights,
are often what runs out. Grouped-query attention (`kv_heads` smaller than the attention heads)
and quantization are how teams make it fit.

> [!NOTE]
> Round the division to 6 decimals before `ceil` or `floor`: floating point can make 2.0
> come out as 2.0000000001 and cost you a GPU.
