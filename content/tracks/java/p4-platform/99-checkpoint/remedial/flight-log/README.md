# Flight Log

Practice for *Checkpoint 4*. `Flight` (already written) has the local time of departure and arrival, each
in its own zone.

## 1. `Flights`

| Method | Does |
| --- | --- |
| `minutes(flight)` | The **real** duration: 23:00 in Lisbon to 07:00 the next day in Lisbon is 420 minutes on the night when the clocks go forward |
| `daysLater(flight)` | How many calendar days the arrival date is after the departure date: 0, 1, or -1 when it lands "yesterday" |
| `read(file)` | The flights of a UTF-8 file. Each line is `code,from,departs,to,arrives`, such as `TP87,Europe/Lisbon,2026-07-01T10:15,America/Sao_Paulo,2026-07-01T16:30` |

`read` skips blank lines and lines that start with `#`, but they count in the line numbers. A bad line
is an `IllegalArgumentException` with the message `line 3: ` and the line itself, and with the original
exception as its cause when there is one. A missing file is a `NoSuchFileException`.

## 2. `Csv.write(file, type, rows)`

Writes records as CSV, for **any** record type, with reflection:

- The header has the names in `@Column("...")`, in declaration order. A component without `@Column` is
  left out.
- One line for each row, every line ending with `\n`. A `null` is an empty field.
- A value with a comma, a double quote or a line break goes between double quotes, and each double quote
  inside is written twice: `say "hi"` becomes `"say ""hi"""`.
- It creates the folder when needed, writes a temporary file **in the same folder** and moves it over the
  target with `ATOMIC_MOVE`. No temporary file stays behind.

> [!TIP]
> `departs.atZone(from)`, `Duration.between` on two `ZonedDateTime`, `ChronoUnit.DAYS.between` on two
> `LocalDate`; `Files.newBufferedReader` in try-with-resources; `type.getRecordComponents()`,
> `component.getAccessor().invoke(row)`; `Files.createTempFile(folder, ...)`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
