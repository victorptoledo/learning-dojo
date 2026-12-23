Put it together so that `python loglens.py QUERY [FILE ...]` works in a terminal and in a pipe.

| Option | Does |
| --- | --- |
| no files, or `-` | reads standard input |
| a name that ends in `.gz` | is decompressed while it is read |
| `--by FIELD` | prints a table of `summarize`: a header with the names of the columns, then one line per group |
| `--measure FIELD` | with `--by`, adds `mean`, `p95` and `max`; without `--by` it is an error |
| `--top N` | only the first N records or groups |
| `--json` | one JSON object per line: the records as they are, or the groups |

- Without `--by` or `--json`, a record is one line: `ts`, the level in capitals and padded to 5, `msg`, and then the other
  fields as `key=value` in their own order, with values written as in the queries:

  ```text
  2026-12-01T10:00:00Z ERROR Payment failed route=/pay ms=251 http={"status": 502}
  ```

  A missing `ts` or `level` is written as `-`. In the table, columns are separated by at least two spaces, and `None` is `-`.
- Files are read in the order given. Bytes that are not UTF-8 do not stop the program.
- Empty lines are ignored. Other lines that are not records are skipped, and counted at the end on **standard error**:
  `loglens: skipped 2 lines that are not records`.
- Exit codes, as in `grep`: **0** when something was printed, **1** when nothing matched, **2** for a wrong query, a wrong
  option or a file that cannot be read, with a message on standard error and no traceback.

> [!IMPORTANT]
> Without `--by`, print each record **as you find it**. A pipe such as `tail -f app.log | python loglens.py error` never
> ends, and with `--top 5` the program must stop after five records, without reading the rest.
