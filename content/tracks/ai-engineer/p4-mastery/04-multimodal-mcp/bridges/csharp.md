---
from: csharp
status: draft
concept: "Multimodal input and MCP"
from_way: "IFormFile uploads stored as is, and custom connectors per product."
native_way: "Validated media sent as content blocks, and MCP servers with the C# SDK."
sensei_tip: "The ModelContextProtocol C# SDK maps [McpServerTool] methods to tools and plugs into ASP.NET Core for the Streamable HTTP transport."
---

| .NET | AI engineering |
| --- | --- |
| `IFormFile.ContentType` | untrusted; check the bytes |
| ImageSharp | resize and strip metadata |
| `[McpServerTool]` | MCP tools |
| Azure AI Speech | STT and TTS |
