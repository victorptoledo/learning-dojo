---
from: javascript
status: draft
concept: "Compression"
from_way: "CompressionStream in browsers, node:zlib on the server, and Brotli or gzip from the CDN."
native_way: "Why those codecs work, and when compression is unsafe or useless."
sensei_tip: "new CompressionStream(\"gzip\") is DEFLATE in the browser; servers usually precompress static assets with Brotli at build time rather than per request."
---

| JavaScript | Algorithm |
| --- | --- |
| `CompressionStream("gzip")` | DEFLATE |
| `zlib.brotliCompress` | Brotli (LZ77 + Huffman + dictionary) |
| `zlib.zstdCompress` (Node 22.15+) | zstd |
| `Content-Encoding: br` | Brotli on the wire |
