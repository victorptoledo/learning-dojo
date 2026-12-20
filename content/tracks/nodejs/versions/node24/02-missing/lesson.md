# What Node.js 24 Lacks Next to 26

The phases of this track teach Node.js 26, which is the next LTS line after 24. What 26 has and
24 lacks came in 25 and 26, mostly new globals and methods: on 24 they are `undefined`, and a
call fails only when it runs. This lesson lists them with the 24 way to write each. It relies on
the previous lesson and on The File System, Paths and URLs (Fundamentals).

TypeScript with `"lib": ["esnext"]` accepts all of this, so declare
`"engines": { "node": ">=24" }` and run the tests on Node.js 24 in CI.

## JavaScript (V8)

| Feature | Since | On 24 |
| --- | --- | --- |
| `Temporal` (dates, times, time zones, durations) | 26 | `Date` in UTC, or a date library |
| `Map.prototype.getOrInsert()`, `getOrInsertComputed()` | 26 | `get`, then `set` when missing |
| `Iterator.concat(a, b)` | 26 | A generator: `function* concat(...its) { for (const it of its) yield* it; }` |
| `Uint8Array.fromBase64()`, `.toBase64()`, `.fromHex()`, `.toHex()` | 25 | `Buffer.from(text, "base64")`, `buffer.toString("base64url")`, `"hex"` |

```ts
// 26
const late = Temporal.PlainDate.from("2026-01-31").add({ months: 1 });   // 2026-02-28
groups.getOrInsertComputed(order.customer, () => []).push(order);

// 24
const date = new Date("2026-01-31T00:00:00Z");
date.setUTCDate(date.getUTCDate() + 30);
let list = groups.get(order.customer);
if (list === undefined) {
  list = [];
  groups.set(order.customer, list);
}
list.push(order);
```

`Date` arithmetic is where 24 code goes wrong most: work in UTC (`setUTCDate`, `getUTCMonth`),
never with local time, or daylight-saving changes move the result by an hour.

## Node.js APIs

| Feature | Since | On 24 |
| --- | --- | --- |
| `--allow-net` in the permission model | 25 | Network limits in a firewall or proxy |
| Web Storage (`localStorage`, with `--localstorage-file` from 26) | 25 | A file or `node:sqlite` |
| `ErrorEvent` as a global | 25 | Not available |

## Removed after 24

25 and 26 remove what 24 deprecated: `fs.F_OK` and the other constants on `fs`, `SlowBuffer`,
`http` `writeHeader()`, the `_stream_*` modules, creating `REPLServer` without `new`. Code that
avoids these on 24 upgrades cleanly. The upgrade lesson covers each.

## Further reading

- [Node.js 25.0.0 release notes](https://nodejs.org/en/blog/release/v25.0.0)
- [Node.js 26.0.0 release notes](https://nodejs.org/en/blog/release/v26.0.0)
