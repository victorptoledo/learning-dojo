---
from: go
status: draft
concept: "Multimodal input and MCP"
from_way: "http.DetectContentType for uploads and hand-written JSON-RPC handlers."
native_way: "The same sniffing and limits, and MCP servers with the Go SDK over stdio or HTTP."
sensei_tip: "http.DetectContentType sniffs the first 512 bytes, as the kata's sniff does; image.DecodeConfig reads dimensions without decoding the whole image."
---

| Go | AI engineering |
| --- | --- |
| `http.DetectContentType` | sniffing |
| `image.DecodeConfig` | dimensions from headers |
| MCP Go SDK | servers and clients |
| `encoding/json` with `json.RawMessage` | JSON-RPC envelopes |
