Sync the shared folder:

```go
func SyncDir(dir string, from, to time.Time, minFree time.Duration) (report Report, changed bool, err error)
```

- Read every file of `dir` whose name ends in `.ics` (not folders, not subfolders), and build
  the `Report` of `[from, to)` with `From` and `To` in UTC. `Busy` is `[]` in the JSON, never
  `null`.
- Write it to `dir/busy.json` with `json.MarshalIndent(report, "", "  ")` and a final newline,
  **atomically**: a temporary file in the same folder, synced and closed, then renamed over
  `busy.json`. No temporary file stays behind, on success or failure.
- When `busy.json` already holds exactly those bytes, do not write it (its modification
  time stays) and return `changed == false`.
- A file that does not parse stops the sync and leaves `busy.json` alone. The error starts
  with the file name, `broken.ics: line 2: ...`, and still wraps the `*ParseError`
  (`fmt.Errorf("%s: %w", ...)`), so `errors.As` finds it.
- **Stay inside the folder.** A shared folder can hold a symbolic link to
  `/home/someone/private.ics`. Open everything through `os.OpenRoot(dir)`: its methods refuse
  any path or link that leads outside the root, while a link to another file inside it works.
