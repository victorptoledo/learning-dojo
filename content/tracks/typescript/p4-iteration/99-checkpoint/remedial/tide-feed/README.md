# Tide Feed

Practice for *Checkpoint 4*. A buoy sends its measurements as UTF-8 bytes: records separated by
`;`, each written `place=metres`, such as `Faro=1.8;Olhão=2.1;`. Write `tides.ts` as a pipeline of
**async generators**. Every source may be an async iterable or a plain one: `for await` reads both.

| Function | Does |
| --- | --- |
| `records(chunks)` | Turns `Uint8Array` chunks into the texts between the `;`. A record may be split across chunks, and **so may a multi-byte character**. Empty records are skipped. A last record without its `;` counts |
| `tides(texts)` | A `Tide` (`{ place, metres }`) for each record. One without exactly one `=`, with an empty place, or whose metres are not a finite number (an empty text included) is skipped |
| `batches(source, size)` | Arrays of `size` items, the last one maybe shorter. It gives a batch **as soon as** it is full. A `size` that is not a positive integer throws a `RangeError` on the first read |
| `firstAbove(source, metres)` | The first tide higher than `metres`, or `undefined`. It stops reading as soon as it finds it, which **closes** the source |

Tools: `async function*`, `for await`, `TextDecoder` with `{ stream: true }` and a last
`decode()`, `return` inside a loop.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
