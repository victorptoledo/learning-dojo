# Where Did the Disk Space Go?

Practice for *Checkpoint 1*. A tool that prints the largest files under a folder:

```text
$ node bin.ts photos
  2048  2024/beach.jpg
   512  notes.txt
```

Write three functions in `big.ts`. `bin.ts` is done.

| Function | Does |
| --- | --- |
| `largest(root, count)` | the `count` largest regular files under `root`, in all sub-folders, as `{ file, size }`. Largest first; files of the same size sorted by name. `file` is relative to `root`, with `/` separators |
| `format(files)` | one line per file: the size, aligned to the right to the width of the longest size but at least 6 characters, two spaces, the name |
| `main(argv, io)` | `big <folder> [count]`; the count is 5 when it is missing |

| Situation in `main` | Output | Exit code |
| --- | --- | --- |
| fine, also with no files at all | the lines on stdout | `0` |
| no folder, too many arguments, or a count that is not a whole number of at least 1 | `usage: big <folder> [count]` on stderr | `2` |
| the folder does not exist (`ENOENT`) | `error: no such folder: <folder>` on stderr | `2` |

`readdir(root, { recursive: true, withFileTypes: true })` from `node:fs/promises` gives every entry with its `parentPath`.
`stat` gives the size. `path.relative` makes the name.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
