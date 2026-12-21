# Cleanup Without using

A Node.js 22 build tool opens files and creates temporary folders, and must release them in the
right order even when a step fails. Node.js 24 has `await using` and `AsyncDisposableStack` for
this; on 22 you write the helper yourself, together with the `RegExp.escape` that 22 also lacks.
Press **Enter** to create the kata folder and open it.
