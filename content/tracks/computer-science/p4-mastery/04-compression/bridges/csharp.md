---
from: csharp
status: draft
concept: "Compression"
from_way: "GZipStream, BrotliStream, ZipArchive and ResponseCompression middleware."
native_way: "The entropy limit and the algorithm families those streams implement."
sensei_tip: "ASP.NET Core's response compression is off for HTTPS by default because of BREACH; turn it on only for responses that do not mix secrets with user input."
---

| .NET | Algorithm |
| --- | --- |
| `GZipStream`, `DeflateStream` | DEFLATE |
| `BrotliStream` | Brotli |
| `ZipArchive` | DEFLATE per entry |
| `EnableForHttps` | BREACH trade-off |
