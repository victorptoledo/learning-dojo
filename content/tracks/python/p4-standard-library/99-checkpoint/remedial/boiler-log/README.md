# Boiler Log

Practice for *Checkpoint 4*. A boiler writes its readings to a CSV file with the columns `time`
and `celsius`. Write three functions in `boiler.py`. `Reading(at, celsius)` is already written.

**`read_log(path, zone) -> tuple[list[Reading], list[int]]`** returns the good readings in file
order and the **line numbers** of the bad rows (the header is line 1). The file is UTF-8, maybe
with a BOM, and always has the header.

- `time` is a local time in `zone` (such as `"Europe/Lisbon"`), written exactly
  `YYYY-MM-DD HH:MM` with ASCII digits. `at` is that moment as an aware `datetime` in **UTC**.
- `celsius` is a number that `float()` accepts.
- A row with a bad field or a missing field is a bad row. Blank rows are skipped.
- On the night the clocks go back an hour repeats; take the first of the two (`fold=0`, the
  default).

**`daily_max(readings, zone) -> dict[date, float]`** maps each **local** day in `zone` to its
highest temperature, with the days in order.

**`save_report(report, target)`** writes the result of `daily_max` as UTF-8 JSON, such as
`{"2026-11-14": 61.5}`. Another program reads `target` at any time, so write a temporary file
**in the same folder** and move it over `target` with `os.replace`. If anything fails, the old
file stays, the temporary file is removed and the error propagates.

Tools: `csv.DictReader` with `newline=""` and `encoding="utf-8-sig"`, `reader.line_num`,
`re.fullmatch` with `re.ASCII`, `datetime.strptime`, `zoneinfo.ZoneInfo`, `astimezone(UTC)`,
`tempfile`, `os.replace`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
