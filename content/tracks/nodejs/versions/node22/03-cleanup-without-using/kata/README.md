# Cleanup Without using

This tool supports **Node.js 22**, so it cannot use what arrived in 24: `using` and
`await using`, `DisposableStack`, `AsyncDisposableStack`, `SuppressedError`, `Symbol.dispose`
and `RegExp.escape`. The dojo runs Node.js 26, so tests whose names contain `structure` check
that `cleanup.ts` does not use them. Write it:

1. `withResources(fn)` calls `fn(defer)`. `defer(cleanup)` registers a function (it may return a
   promise) to run when `fn` has finished, whether it returned or threw.
   - The cleanups run **last registered first**, one at a time, each awaited.
   - Every cleanup runs, even when an earlier one throws.
   - If no cleanup threw, `withResources` returns what `fn` returned, or rethrows **the same**
     error `fn` threw.
   - If a cleanup threw, it throws an `AggregateError` with the message `"cleanup failed"`. Its
     `errors` are the error of `fn` (when there was one) followed by the cleanup errors, in the
     order the cleanups ran.
2. `tempDir(prefix, defer)` creates a folder with `mkdtemp` under `os.tmpdir()`, registers its
   recursive removal with `defer`, and returns its path.
3. `openFile(path, flags, defer)` opens a `FileHandle` with `fs/promises` `open`, registers
   `handle.close()`, and returns the handle.
4. `escapeRegExp(text)` puts a backslash before each of `\ ^ $ . * + ? ( ) [ ] { } | /`, so
   `new RegExp(escapeRegExp(text))` matches `text` literally, also with the `u` flag.
