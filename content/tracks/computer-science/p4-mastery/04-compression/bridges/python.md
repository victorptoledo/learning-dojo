---
from: python
status: draft
concept: "Compression"
from_way: "zlib, gzip, bz2, lzma and compression.zstd in the standard library."
native_way: "The algorithms behind them and how to choose between them."
sensei_tip: "Python 3.14 added compression.zstd to the standard library; zlib.compress(data, level) is DEFLATE, and bz2 is Burrows-Wheeler."
---

| Python module | Algorithm |
| --- | --- |
| `zlib`, `gzip` | DEFLATE (LZ77 + Huffman) |
| `bz2` | Burrows-Wheeler + Huffman |
| `lzma` | LZMA (LZ77 + range coding) |
| `compression.zstd` | zstd (LZ77 + ANS) |
