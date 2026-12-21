# What Node.js 26 Added over 24

Node.js 26 came out in May 2026 and became the LTS line in October 2026; it receives fixes until
April 2029. It is the release the phases of this track teach. This lesson collects what is new
since 24, including what first shipped in the short-lived 25, so you can tell 26 code from older
code. It relies on the Fundamentals phase.

## Temporal

`Temporal` is on by default: a date and time API with separate types for what `Date` mixed up.

| Type | Holds | Example |
| --- | --- | --- |
| `Temporal.PlainDate` | A calendar day | `Temporal.PlainDate.from("2026-01-31").add({ months: 1 })` gives 2026-02-28 |
| `Temporal.PlainDateTime` | A day and a time, no zone | A meeting "at 10:00" |
| `Temporal.ZonedDateTime` | An instant in a time zone, with daylight saving | `.withTimeZone("America/Sao_Paulo")` |
| `Temporal.Instant` | An exact moment | `Temporal.Now.instant()` |
| `Temporal.Duration` | An amount of time | `from.until(to).days` |

All of them are immutable, and invalid input throws `RangeError`; pass
`{ overflow: "reject" }` to refuse `2026-02-30` instead of clamping it.

## JavaScript (V8 14.1 to 14.6)

```ts
const byCustomer = new Map<string, Invoice[]>();
byCustomer.getOrInsertComputed(invoice.customer, () => []).push(invoice);

const token = bytes.toBase64({ alphabet: "base64url", omitPadding: true });
const back = Uint8Array.fromBase64(token, { alphabet: "base64url" });

for (const line of Iterator.concat(header.values(), rows.values())) { ... }
```

- `Map` and `WeakMap` gain `getOrInsert(key, value)` and `getOrInsertComputed(key, fn)`.
- `Iterator.concat(...)` chains iterators lazily.
- `Uint8Array.fromBase64`, `toBase64`, `fromHex` and `toHex`, the same in browsers.
- `JSON.stringify` is much faster (V8 14.1, in 25).

## Node.js APIs

- **`--allow-net`** (25): with `--permission`, network access is denied unless allowed.
- **Web Storage** (25): `localStorage` and `sessionStorage`; since 26, `localStorage` needs
  `--localstorage-file=path` and is `undefined` without it.
- **`ErrorEvent`** is a global (25), and the compile cache is portable between folders.
- **Undici 8** behind `fetch`.
- `assert` messages accept printf-style placeholders.

## Removed

25 and 26 removed many long-deprecated APIs: `fs.F_OK` and the other constants on `fs`,
`SlowBuffer`, `http` `writeHeader()`, the `_stream_*` modules, `assert.CallTracker` and
`--experimental-transform-types`; `module.register()` is deprecated. The upgrade lesson of the
Node.js 24 folder covers each.

## Further reading

- [Node.js 26.0.0 release notes](https://nodejs.org/en/blog/release/v26.0.0)
- [Node.js 25.0.0 release notes](https://nodejs.org/en/blog/release/v25.0.0)
- [Temporal documentation (MDN)](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Temporal)
