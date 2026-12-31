# Film Ranges

Practice for *Hello, HTTP*. A video player does not want the whole file. It asks with `Range: bytes=1000-1999`, and the server answers `206 Partial Content`. Write `Ranges.answer(String range, long size)` for a file of `size` bytes. `range` is the value of the header, or `null`.

It returns an `Answer(status, from, to, headers)`. `from` and `to` are the first and the last byte that you send, **both included**.

| The header | Status | Bytes |
| --- | --- | --- |
| none | `200` | the whole file |
| `bytes=0-99` | `206` | the first 100 bytes |
| `bytes=1000-` | `206` | from byte 1000 to the end |
| `bytes=-500` | `206` | the **last** 500 bytes, or everything when the file is smaller |
| `bytes=900-5000` with 1000 bytes | `206` | 900 to 999: an end behind the file is no mistake |
| `bytes=1000-` with 1000 bytes, or `bytes=-0` | `416` | none: `from` is 0 and `to` is -1 |
| another unit, several ranges (`0-1,5-6`), an end before the start, or any other text | `200` | the whole file: a server may always ignore this header |

The headers, a map:

- always `Accept-Ranges: bytes`;
- `Content-Length`: how many bytes you send;
- with `206`: `Content-Range: bytes 0-99/1000`, and with `416`: `Content-Range: bytes */1000`.

An empty file (`size` 0) with no header is `200`, from 0 to -1, with the length `0`. Numbers in the header can be larger than a `long`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
