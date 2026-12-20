# Media and MCP

Two pieces of plumbing every multimodal or tool-using feature needs, standard library only.

## 1. `media.py`: images for a model

- `sniff(data)`: the media type from the **magic bytes**, never from a file name:
  `89 50 4E 47 0D 0A 1A 0A` → `image/png`, `FF D8 FF` → `image/jpeg`, `GIF87a` or `GIF89a` →
  `image/gif`, `RIFF....WEBP` → `image/webp`. Anything else is a `ValueError`.
- `dimensions(data) -> (width, height)`:
  - PNG: the `IHDR` chunk; width and height are big-endian 32-bit at bytes 16 and 20;
  - GIF: little-endian 16-bit at bytes 6 and 8;
  - JPEG: walk the segments (`FF`, marker, big-endian 16-bit length that includes itself) until
    a start-of-frame marker `C0` to `CF` other than `C4`, `C8` and `CC`; after the length comes
    one precision byte, then height, then width (16-bit big-endian);
  - WebP: only the extended `VP8X` form: width − 1 and height − 1 as 24-bit little-endian at bytes
    24 and 27.
  A truncated or unsupported header is a `ValueError`.
- `fit(width, height, max_edge=1568)`: images whose long edge is above `max_edge` are scaled
  down so the long edge is exactly `max_edge`, keeping the aspect ratio and rounding the short
  edge **down** (at least 1).
- `image_tokens(width, height, max_edge=1568)`: after fitting, one token per 28 × 28 patch:
  `ceil(w / 28) * ceil(h / 28)`. This is the kata's simplified model; real providers document
  their own resizing and pricing, so always check the current docs.
- `image_block(data, max_bytes=5 MiB)`: a content block
  `{"type": "image", "source": {"type": "base64", "media_type": ..., "data": ...}}`, or a
  `ValueError` when the image is larger than `max_bytes`.

## 2. `mcp.py`: the core of an MCP server

`McpServer(name, version)` registers tools with the given `tool(name, description,
input_schema)` decorator. Write `handle(message: str) -> str | None`, which takes one JSON-RPC
2.0 message and returns the reply as a JSON string, or `None`:

| Input | Reply |
| --- | --- |
| not JSON | error `-32700`, `id` `null` |
| not an object, `jsonrpc` not `"2.0"`, or no string `method` | error `-32600` (with the `id` if there is one) |
| a **notification** (no `id`) | `None`, whatever the method |
| `initialize` | `protocolVersion` (the client's if it is in `SUPPORTED_VERSIONS`, otherwise the last one), `capabilities: {"tools": {}}`, `serverInfo: {name, version}` |
| `ping` | an empty result `{}` |
| `tools/list` | `{"tools": [{name, description, inputSchema}, ...]}` in registration order |
| `tools/call` with an unknown tool | error `-32602` |
| `tools/call` | see below |
| any other method | error `-32601` |

A result is `{"jsonrpc": "2.0", "id": ..., "result": {...}}`; an error is
`{"jsonrpc": "2.0", "id": ..., "error": {"code": ..., "message": "..."}}`.

`tools/call` takes `params.name` and `params.arguments` (default `{}`). A **tool** problem is not
a protocol error: it is a normal result the model can read and correct:

- a required argument (from the schema's `required`) is missing → `isError: true` with a text
  naming it;
- the tool raises → `isError: true` with the exception's message as text;
- otherwise the return value as text (strings as they are, anything else with `json.dumps`) and
  `isError: false`.

Results look like `{"content": [{"type": "text", "text": "..."}], "isError": false}`.

There are 2 tests in `tests/test_visible.py` and 12 hidden ones.
