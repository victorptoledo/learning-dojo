# Moving Node.js 24 Code to 26

Node.js 26 (May 2026, LTS since October 2026) is the line this track teaches. Between 24 and 26
sits 25, which removed a long list of APIs that had been deprecated for years; 26 removed a few
more and turned `Temporal` on. Code that ran on 24 without deprecation warnings usually runs on
26 unchanged. This lesson is a plan in small steps, each easy to undo. It relies on the previous
lessons of this folder and on Error Handling, Configuration and Testing with node:test
(Intermediate).

## Step 1: run CI on 26, keep 24

```bash
NODE_OPTIONS=--throw-deprecation npm test
```

Run it on 24 first: every deprecation warning on 24 is a likely removal on 26. Then add 26 to the
matrix and reinstall dependencies there (`npm ci`), so native addons are rebuilt for the new ABI.

## Step 2: replace what 25 removed

| Removed in 25 | What to use |
| --- | --- |
| `fs.F_OK`, `fs.R_OK`, `fs.W_OK`, `fs.X_OK` | `fs.constants.F_OK` and the others |
| `SlowBuffer` | `Buffer.allocUnsafeSlow()` |
| `fs.rmdir(path, { recursive: true })` | `fs.rm(path, { recursive: true })` |
| `assert.CallTracker`; `assert.fail()` with several arguments | `mock.fn()` from `node:test`; `assert.fail(message)` |
| `REPLServer` and `process.on("multipleResolves")` | `new REPLServer()`; nothing |
| A callback to `worker.terminate()` | `await worker.terminate()` |

## Step 3: replace what 26 removed or deprecated

| In 26 | What to do |
| --- | --- |
| `http` `writeHeader()` removed | `res.writeHead()` |
| `_stream_readable`, `_stream_writable`, `_stream_transform` and the other `_stream_*` modules removed | Import from `node:stream` |
| `--experimental-transform-types` removed | Type stripping only: replace `enum` and `namespace` with objects and modules |
| `module.register()` deprecated at run time | `module.registerHooks()` |
| `localStorage` is `undefined` without `--localstorage-file` | Pass the file, or keep the data elsewhere |

## Step 4: raise the floor and adopt

Set `"engines": { "node": ">=26" }` and drop 24 from CI. Then adopt, one change at a time:

- `Temporal` for dates, time zones and durations instead of `Date` arithmetic.
- `map.getOrInsertComputed(key, () => [])` for grouping, and `Iterator.concat`.
- `bytes.toBase64()`, `Uint8Array.fromBase64()` and the hex methods in code shared with
  browsers.
- `--allow-net` in the permission model, so a service reaches only the hosts it needs.

## Summary

Clear the deprecation warnings on 24 first; test on 26 and rebuild native addons; replace the
APIs that 25 and 26 removed, including `writeHeader`, the `_stream_*` modules and
`--experimental-transform-types`; raise `engines` last, then adopt `Temporal` and the other 26
features.

## Further reading

- [Node.js 25.0.0 release notes](https://nodejs.org/en/blog/release/v25.0.0)
- [Node.js 26.0.0 release notes](https://nodejs.org/en/blog/release/v26.0.0)
- [Deprecated APIs](https://nodejs.org/api/deprecations.html)
