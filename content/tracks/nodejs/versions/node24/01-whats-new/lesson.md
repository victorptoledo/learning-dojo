# What Node.js 24 Added over 22

Node.js 24 came out in May 2025, became the LTS line in October 2025, and receives fixes until
April 2028. The phases teach Node.js 26; this lesson lists what 24 added over 22, including what
first shipped in the short-lived 23, so you know what you can count on in a 24 codebase. It
relies on the Fundamentals phase.

## Explicit resource management

V8 13.6 brings `using` and `await using`. A value with a `Symbol.dispose` (or
`Symbol.asyncDispose`) method is released when the block ends, even on an error, in reverse
order of declaration:

```ts
import { open } from "node:fs/promises";

async function firstLine(path: string): Promise<string> {
  await using file = await open(path);   // FileHandle has Symbol.asyncDispose
  for await (const line of file.readLines()) {
    return line;
  }
  return "";
}
```

`DisposableStack` and `AsyncDisposableStack` collect several resources, and `SuppressedError`
reports an error thrown while disposing after another error.

## More JavaScript

| Feature | What it does |
| --- | --- |
| `RegExp.escape(text)` | Escapes text to match it literally in a pattern |
| `Promise.try(fn)` | Runs `fn` and gives a promise, also when `fn` throws synchronously |
| `Error.isError(value)` | Tells real errors apart, also across realms |
| `Float16Array` | Half-precision floats, for graphics and machine learning |
| RegExp modifiers, `(?i:abc)` | A flag for part of a pattern |
| Duplicate named groups | The same group name in different alternatives of one pattern |

## Node.js APIs

- **`URLPattern` is a global**: `new URLPattern({ pathname: "/users/:id" }).exec(url)` gives
  the parameters.
- **`--permission`**: the permission model is no longer behind `--experimental-permission`.
  With it, file system access, child processes and workers are denied unless allowed, as in
  `node --permission --allow-fs-read=./data app.js`.
- **The test runner waits for subtests** automatically; `t.test()` no longer returns a promise
  to await. Global setup and teardown files are supported.
- **`AsyncLocalStorage` uses `AsyncContextFrame`**, a faster implementation of the same API.
- **`require(esm)`** and running `.ts` files by type stripping, also in 22.x, are on by default.
- **npm 11** and **Undici 7** (the HTTP client behind `fetch`).

## Further reading

- [Node.js 24.0.0 release notes](https://nodejs.org/en/blog/release/v24.0.0)
- [Node.js 23.0.0 release notes](https://nodejs.org/en/blog/release/v23.0.0)
- [Permissions](https://nodejs.org/api/permissions.html)
