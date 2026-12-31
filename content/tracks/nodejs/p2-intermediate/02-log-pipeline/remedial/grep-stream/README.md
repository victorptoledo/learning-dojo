# A Small grep

Practice for *Log Pipeline*. The same idea without `Transform`: `pipeline` also accepts **async generator functions**. Each
one gets the output of the step before it and yields its own.

```ts
await pipeline(input, lines, matching("error"), numbered, output);
```

Write four functions in `grep.ts`:

| Function | Does |
| --- | --- |
| `lines(source)` | an async generator over text or `Buffer` chunks: yields one string per line, without `\n` or `\r\n`. A line may be split over chunks. The last line may have no `\n`. Empty lines are kept |
| `matching(word)` | returns an async generator function that lets through only the lines with that word (`includes`), as `{ line, number }`, where `number` is the line's position in the input, from 1 |
| `numbered(source)` | an async generator: yields `"<number>: <line>\n"` for each match |
| `grep(input, output, word)` | connects them with `pipeline` from `node:stream/promises` and resolves with the count of matching lines. When a stream fails, it rejects |

A character like `é` is two bytes, and a chunk can end between them. `StringDecoder` from `node:string_decoder`, or a
`TextDecoder` with `{ stream: true }`, keeps the half until the rest arrives.

You get backpressure for free: `for await` asks for the next chunk only when the step behind has taken the last one.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
