# What Node.js 22 Lacks Next to 26

The phases of this track teach Node.js 26. On a Node.js 22 project some of that code is a
`SyntaxError`, and some uses functions that are `undefined`. This lesson lists what 23 to 26
added, with the 22 way to write each. It relies on the previous lesson and on The File System,
Paths and URLs (Fundamentals).

Nothing in the toolchain stops you from writing 26 code in a 22 project: TypeScript with
`"lib": ["esnext"]` accepts all of it. Declare `"engines": { "node": ">=22" }` in `package.json`,
and above all **run the tests on Node.js 22 in CI**.

## JavaScript (V8)

| Feature | Since | On 22 |
| --- | --- | --- |
| `Promise.try(fn)` | 23 | `new Promise((resolve) => resolve(fn()))` |
| `using` and `await using`, `DisposableStack`, `SuppressedError` | 24 | `try`/`finally` |
| `RegExp.escape(text)` | 24 | A small escaping function, below |
| `Error.isError(value)`, `Float16Array` | 24 | `value instanceof Error`; `Float32Array` |
| RegExp modifiers `(?i:...)`, duplicate named groups | 23 | Separate patterns or flags |
| `Uint8Array.fromBase64()`, `.toBase64()`, `.toHex()` | 25 | `Buffer.from(text, "base64")`, `buffer.toString("base64")` |
| `Map.prototype.getOrInsert()`, `getOrInsertComputed()` | 26 | `get`, then `set` when missing |
| `Iterator.concat()` | 26 | A generator that `yield*`s each iterable |
| `Temporal` | 26 | `Date`, or a date library |

"Since" is the release where the feature is on by default. 23 and 25 are short-lived odd
releases, so a 22 project gets the 23 features by moving to 24, and the 25 features by moving to
26.

```ts
function escapeRegExp(text: string): string {
  return text.replace(/[\\^$.*+?()[\]{}|/]/g, "\\$&");
}
```

`using` is the one the phases use most: `await using file = await open(path)` closes the file
when the block ends, even on an error. On 22:

```ts
const file = await open(path);
try {
  // use file
} finally {
  await file.close();
}
```

## Node.js APIs

| Feature | Since | On 22 |
| --- | --- | --- |
| `URLPattern` as a global | 24 | A regular expression or a router's matcher |
| `--permission` (no longer experimental) | 24 | `--experimental-permission` |
| The test runner waits for subtests on its own | 24 | `await t.test(...)` |
| `AsyncLocalStorage` on `AsyncContextFrame` | 24 | The same API, an older implementation |
| `--allow-net` in the permission model | 25 | Not available |
| `ErrorEvent` as a global | 25 | Not available |

## Removed after 22

Code written for 22 may use APIs that 24 to 26 deprecate or remove: `url.parse()`,
`fs.F_OK` and the other constants on `fs` (removed in 25, use `fs.constants`), `SlowBuffer`
(removed), `tls.createSecurePair` (removed in 24) and the `_stream_*` modules (removed in 26).
The upgrade lessons cover each.

## Further reading

- [Node.js 24.0.0 release notes](https://nodejs.org/en/blog/release/v24.0.0)
- [Node.js 25.0.0 release notes](https://nodejs.org/en/blog/release/v25.0.0)
- [Node.js 26.0.0 release notes](https://nodejs.org/en/blog/release/v26.0.0)
