# The Safe Upload

Practice for *Checkpoint 3*. A visitor uploads a file and also sends its name. Both are untrusted. Write two functions in
`upload.ts`.

**`safeName(name)`** returns the name to use on disk, or throws `UploadError("bad-name")`:

- keep only what comes after the last `/` or `\`: some old browsers send the whole path;
- the rest must match `/^[A-Za-z0-9][A-Za-z0-9 ._-]{0,99}$/`. That refuses `..`, `.bashrc`, an empty name, a NUL byte and names
  that are too long.

**`saveUpload(folder, name, source, maxBytes)`** writes the readable stream `source` to the file and resolves with
`{ file, bytes }`, the full path and its size.

| Rule | How |
| --- | --- |
| an upload never replaces a file | open it with the flag `wx`; `EEXIST` becomes `UploadError("exists")` |
| at most `maxBytes` | count the bytes while they pass, and stop with `UploadError("too-large")`. Do not trust a length that the client sent |
| nothing half-written stays | when anything fails after the file was created, delete it |
| other errors | reject as they are |

`pipeline(source, async function* (chunks) { ... }, createWriteStream(...))` is a good place to count: an error thrown inside
stops every stream.

Careful with the cleanup: after `EEXIST` the file on the disk is not yours. Do not delete it.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
