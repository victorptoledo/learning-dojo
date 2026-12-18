Write `Duplicates`.

| Method | Does |
| --- | --- |
| `find(files, minLines)` | the clones: `Clone(fileA, lineA, fileB, lineB, length)`; `minLines` below 1 is an `IllegalArgumentException` |
| `smells(clones)` | two `duplicated-code` smells per clone, one on each file: `7 lines, also in Quote:3` |

**Normalizing.** Strip each line and squash runs of whitespace to one space; drop empty lines
and lines starting with `//`. Line numbers stay those of the original file (from 1); `length`
counts normalized lines.

**Finding.** Every run of at least `minLines` equal normalized lines at two places is one clone,
reported once, at its start, with its full length (extend it while the next lines are equal).
Two places in one file may not overlap: the second starts after the first ends. Files are
compared in name order; `fileA` and `lineA` are the first place. Sort by `fileA`, `lineA`,
`fileB`, `lineB`.
