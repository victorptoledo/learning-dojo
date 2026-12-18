Prompt caching reuses work for a request whose **prefix** matches an earlier one. The API reads
tools, then the system prompt, then the messages: anything that changes early (a timestamp in
the system prompt) invalidates all that follows.

| Name | Does |
| --- | --- |
| `cache_busters(text)` | `(kind, value)` for each volatile value, in order of position: `timestamp` (`YYYY-MM-DD HH:MM`, optional seconds, `T` or space), `uuid` (lower-case hex 8-4-4-4-12), `request id` (`request`, `trace` or `session`, an optional space, `_` or `-`, `id`, `:` or `=`, and a value of word characters and dashes; any case) |
| `blocks(request)` | each tool as JSON with sorted keys, the system prompt as JSON, each message as JSON with sorted keys |
| `simulate_cache(requests, min_tokens=1024)` | per request `{"read", "write", "uncached"}` tokens |
| `cost(report, price_per_mtok)` | dollars for the input: reads at 0.1×, writes at 1.25×, uncached at 1× the price per million tokens, 6 decimals |

**Simulating.** Block sizes are `estimate_tokens` of each block. A request's prefix is every
block but the last message. If the prefix is under `min_tokens`, nothing is cached: all its
tokens are `uncached`. Otherwise find, among the prefixes cached so far, the one sharing the
most leading blocks with this one; those shared blocks are `read` if they reach `min_tokens`
(else 0); the rest of the prefix is `write`; the last message is `uncached`. Then this prefix
is cached too.
