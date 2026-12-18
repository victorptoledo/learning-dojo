---
from: java
status: draft
concept: "Compression"
from_way: "GZIPOutputStream, ZipOutputStream and Deflater, with libraries for zstd and LZ4."
native_way: "The ideas inside them: entropy, Huffman coding and LZ77 back-references."
sensei_tip: "java.util.zip.Deflater is DEFLATE, that is, LZ77 plus canonical Huffman codes; its levels trade the effort spent finding back-references for ratio."
---

| Java API | Inside |
| --- | --- |
| `Deflater`, `GZIPOutputStream` | LZ77 + Huffman |
| `ZipOutputStream` | DEFLATE per entry |
| zstd-jni | LZ77 + ANS |
| `ImageIO` JPEG | DCT, quantisation, Huffman |
