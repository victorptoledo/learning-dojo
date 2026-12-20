---
from: go
status: draft
concept: "Compression"
from_way: "compress/gzip, compress/flate, archive/zip, and klauspost/compress for zstd."
native_way: "The algorithms behind those packages and how to choose."
sensei_tip: "compress/flate exposes the DEFLATE levels and a HuffmanOnly mode: Huffman coding without LZ77, which shows what each half contributes."
---

| Go | Algorithm |
| --- | --- |
| `compress/flate` | LZ77 + Huffman |
| `flate.HuffmanOnly` | Huffman alone |
| `compress/bzip2` | Burrows-Wheeler (decompress only) |
| `klauspost/compress/zstd` | zstd |
