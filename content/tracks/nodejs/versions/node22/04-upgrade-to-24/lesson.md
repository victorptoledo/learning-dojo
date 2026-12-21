# Moving Node.js 22 Code to 24

Node.js 24 (May 2025, LTS since October 2025) updates V8 to 13.6 and npm to 11. Most 22 code
runs unchanged; the work is rebuilding native addons, and acting on a handful of new
deprecations before they become removals in 25 and 26. This lesson is a plan in small steps,
each easy to undo. It relies on the previous lessons of this folder and on Error Handling,
Configuration and Testing with node:test (Intermediate).

## Step 1: run CI on 24, keep 22

Add Node.js 24 to the CI matrix next to 22, and run with deprecations shown as errors:

```bash
NODE_OPTIONS=--throw-deprecation npm test
```

**Native addons** (packages with C++ code, such as image or database drivers) are built for one
ABI version. Reinstall dependencies on 24 (`npm ci`), and update packages that ship prebuilt
binaries to a release that supports 24.

## Step 2: act on the new deprecations

| In 24 | Why it matters | What to do |
| --- | --- | --- |
| `url.parse()` warns at run time (DEP0169) | Not standardised, with security problems | `new URL(input, base)` and `url.searchParams` |
| `spawn` or `execFile` with `args` and `shell: true` warns (DEP0190) | The arguments are joined, not escaped | Pass `args` without a shell, or build one escaped command |
| `fs.F_OK`, `fs.R_OK`, `fs.W_OK`, `fs.X_OK` warn | Removed in 25 | `fs.constants.F_OK` and the others |
| `SlowBuffer` warns | Removed in 25 | `Buffer.allocUnsafeSlow()` |
| `zlib` classes and `REPLServer` without `new` warn | Removed later | Call them with `new` |
| `tls.createSecurePair` and `dirent.path` removed | | `tls.TLSSocket`; `dirent.parentPath` |

## Step 3: check the changed behaviour

- **The test runner waits for subtests**: `t.test()` no longer returns a promise you must
  await, and a test ends only when its subtests do. Tests that relied on the old timing may
  change; remove the now-useless `await` gradually.
- **`AsyncLocalStorage` uses `AsyncContextFrame`**: the API is the same and faster, but code
  that relied on context leaking in edge cases may see different values.
- **The permission model flag** is `--permission` instead of `--experimental-permission`.
- **npm 11** comes with 24; check the lockfile and the CI's `npm` commands.

## Step 4: raise the floor and adopt

Set `"engines": { "node": ">=24" }` and drop 22 from CI. Then adopt, one change at a time:
`await using` for file handles and other resources, `URLPattern` for routing, `RegExp.escape`,
`Promise.try`, and `--permission` with `--allow-fs-read` and `--allow-fs-write` in production.

## Summary

Test on 24 with deprecations as errors; rebuild native addons; replace `url.parse`, shell
arguments, `fs.F_OK` and `SlowBuffer`; check tests with subtests and the permission flag; raise
`engines` last, then adopt the 24 features.

## Further reading

- [Node.js 24.0.0 release notes](https://nodejs.org/en/blog/release/v24.0.0)
- [Deprecated APIs](https://nodejs.org/api/deprecations.html)
