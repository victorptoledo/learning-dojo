---
from: java
status: draft
concept: "Multimodal input and MCP"
from_way: "Spring endpoints that accept multipart uploads and call REST APIs for every integration."
native_way: "Content blocks for images and documents, and MCP servers that expose tools once for every AI host."
sensei_tip: "Spring AI and the MCP Java SDK can expose @Tool-annotated methods as an MCP server; validate uploads with Apache Tika's type detection, which reads magic bytes like the kata does."
---

| Java | AI engineering |
| --- | --- |
| `MultipartFile.getContentType()` | untrusted; sniff the bytes |
| `ImageIO` | resize and crop before sending |
| REST client per integration | one MCP server, many hosts |
| `@ExceptionHandler` | tool errors as `isError` results |
