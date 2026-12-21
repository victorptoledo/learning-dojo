# What Node.js 22 Added over 20

Node.js 22 came out in April 2024 and became the long-term support (LTS) line in October 2024;
it receives fixes until April 2027. The phases of this track teach Node.js 26; this lesson lists
what 22 added over 20, including what later 22.x releases brought, so you know what you can
count on in a Node.js 22 codebase. It relies on the Fundamentals phase.

## require() of ES modules

A CommonJS file can `require()` an ES module, as long as the module graph has no top-level
`await` (otherwise `ERR_REQUIRE_ASYNC_MODULE`). It shipped behind `--experimental-require-module`
in 22.0 and is on by default since 22.12. `process.features.require_module` tells whether it is
available. This ends the "ESM-only package in a CommonJS project" problem for most libraries.

## TypeScript by type stripping

Since 22.18, `node app.ts` runs TypeScript files by removing the types, with no warning. It does
not check the types, and syntax that generates code (`enum`, `namespace`, parameter properties)
is not supported; keep `tsc --noEmit` for checking, as the dojo does.

## Built into the runtime

| Feature | What it replaces |
| --- | --- |
| A global `WebSocket` client | The `ws` package for clients |
| `fs.glob()`, `fs.globSync()`, `fsPromises.glob()` | The `glob` package |
| `node --run <script>` | `npm run` for simple scripts, faster to start |
| `node --watch` (stable) | `nodemon` |
| `node:sqlite` (`DatabaseSync`, experimental) | `better-sqlite3` for simple uses |

## V8 12.4

- **Iterator helpers**: `iterator.map()`, `filter()`, `take()`, `drop()`, `toArray()` work lazily
  on any iterator, such as `map.values()`.
- **Set methods**: `union`, `intersection`, `difference`, `symmetricDifference`, `isSubsetOf`.
- **`Array.fromAsync()`** collects an async iterable into an array.
- The **Maglev** compiler is on by default, which helps short-lived command-line programs.

```js
const active = new Set(["ana", "bruno"]);
const admins = new Set(["bruno", "carla"]);
active.intersection(admins);                      // Set { "bruno" }
users.values().filter((u) => u.active).take(10).toArray();
```

## Streams and performance

The default `highWaterMark` of streams grew from 16 KiB to 64 KiB, which speeds up most stream
code at the cost of some memory; `stream.setDefaultHighWaterMark()` changes it. Creating an
`AbortSignal` got faster, which helps `fetch` and the test runner.

## Further reading

- [Node.js 22 is now available!](https://nodejs.org/en/blog/announcements/v22-release-announce)
- [Modules: TypeScript (Node.js 22)](https://nodejs.org/docs/latest-v22.x/api/typescript.html)
- [Node.js release schedule](https://github.com/nodejs/release#release-schedule)
