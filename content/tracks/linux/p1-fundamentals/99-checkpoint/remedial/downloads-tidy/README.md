# Downloads

Practice for *Checkpoint 1*. Write `tidy.sh DIR`. It looks at the regular files directly in `DIR` (not in its
subdirectories) and prints:

```text
$ bash tidy.sh downloads
files: 4
empty: 1
newest: photo 2.jpg
by first letter:
2 p
1 a
1 r
```

| Line | Meaning |
| --- | --- |
| `files` | how many regular files |
| `empty` | how many of them have no content |
| `newest` | the name of the file that was modified last |
| `by first letter` | `COUNT LETTER` of the names, in lower case: highest count first, equal counts in alphabetical order |

Then it makes `DIR/latest` a **symbolic link** to the newest file, with a **relative** target (only the name),
and replaces an older `latest`. A link is not a regular file, so `latest` never counts.

- Without any file, print `files: 0` and nothing else, and make no link.
- Not exactly one directory: `usage: tidy.sh DIR` on stderr, exit `2`.

Tools: `find "$dir" -maxdepth 1 -type f`, `-empty`, `-printf '%T@ %f\n'` (time and name), `sort -n`, `tail -n 1`,
`cut -d' ' -f2-`, `cut -c1`, `tr '[:upper:]' '[:lower:]'`, `uniq -c`, `sed 's/^ *//'`, `ln -sfn`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
