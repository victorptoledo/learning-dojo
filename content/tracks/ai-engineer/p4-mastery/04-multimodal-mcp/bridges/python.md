---
from: python
status: draft
concept: "Multimodal input and MCP"
from_way: "Pillow scripts for images and ad hoc function calling glue per framework."
native_way: "Validated, resized image blocks and MCP servers written with the official SDK."
sensei_tip: "The MCP Python SDK's FastMCP turns a decorated function into a tool with a schema from its type hints; the kata's decorator does the same by hand."
---

| Python | AI engineering |
| --- | --- |
| Pillow `Image.thumbnail` | downscale before sending |
| `imghdr` (removed), `filetype` | sniff types from bytes |
| `@mcp.tool()` in FastMCP | the kata's `@server.tool(...)` |
| whisper, faster-whisper | speech-to-text |
