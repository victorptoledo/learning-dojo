---
from: javascript
status: draft
concept: "Multimodal input and MCP"
from_way: "File inputs that trust the browser's MIME type, and per-app plugin systems."
native_way: "Server-side sniffing and resizing, and MCP servers with the TypeScript SDK."
sensei_tip: "The TypeScript MCP SDK's server.registerTool with a zod schema gives you validation and the JSON Schema in tools/list in one place."
---

| JavaScript | AI engineering |
| --- | --- |
| `file.type` from the browser | untrusted |
| sharp | resize, crop, strip EXIF |
| MCP TypeScript SDK | servers and clients |
| Web Audio, WebRTC | realtime voice |
