# Sleep Diary

Practice for *Checkpoint 4*. A diary is a folder of `.txt` files, one night per line, written as two
local times:

```text
2026-03-28 23:00 -> 2026-03-29 07:00
```

Write three functions in `diary.go`. `Night` is declared; its struct tags are yours.

| Function | Does |
| --- | --- |
| `ParseNight(line, zone)` | The night of one line. `Slept` is the **real** time between the two moments in `zone`: the night above lasts 7 hours in Lisbon, where the clocks went forward. `Date` is the local date of the **morning**, `2026-03-29`. A line in another form, or one that does not end after it starts, wraps `ErrBadLine` |
| `Read(fsys, zone)` | The nights of every `.txt` file at the root of the `fs.FS`, files in name order and lines in file order. Folders, other files and blank lines are skipped. The first bad line stops it with an error `"<file>:<line>: ..."` (lines count from 1) |
| `Write(path, nights)` | Writes `[{"date":"2026-03-29","minutes":420}]` and a newline to `path`; `[]` for no nights, never `null`. It writes a temporary file in the **same folder** and renames it over `path`, so a reader never sees half a file. No temporary file stays behind, even on error |

`Night.Minutes` is a whole number of minutes.

Tools: `strings.Cut`, `time.ParseInLocation`, `Time.Sub`, `time.DateOnly`, `fs.ReadDir`,
`fs.ReadFile`, `strings.Lines`, `json.Marshal`, `os.CreateTemp(filepath.Dir(path), ...)`, `os.Rename`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
