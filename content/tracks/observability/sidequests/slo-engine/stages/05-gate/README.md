Make `python slo.py [--spec slo.toml] [--db slo.db] COMMAND` work.

| Command | Does |
| --- | --- |
| `ingest FILE.csv...` | reads files with the header `slo,minute,good,total`, all or nothing, and prints `42 rows` |
| `exclude SLO FIRST LAST --by NAME --reason TEXT` | records an exclusion, and prints `exclusion 1` |
| `alerts [--now MINUTE]` | one JSON object per line for the alerts of all objectives, in the order of the file |
| `gate SLO [--now MINUTE] [--override REASON]` | prints `checkout: careful, 18.2% of the budget left` |
| `report [--now MINUTE]` | a Markdown report |

Without `--now`, it is the last minute with data of **any** objective in the file.

| Exit code | Meaning |
| --- | --- |
| 0 | done; `alerts`: none; `gate`: `ship` or `careful` |
| 1 | `alerts`: there are some; `gate`: `freeze` |
| 2 | a mistake: in the specification, a CSV file, a name or an option. Also `gate` with `no data` |

- Every mistake is a line on standard error, and never a traceback. A wrong specification gives **one line per problem**. For a CSV file, name the file and
  the line: `slo: day.csv:17: unknown slo chekout`.
- `--override` lets a release pass a `freeze` with code 0. The reason must not be blank, and is written to standard error:
  `gate: overridden: security fix`. It changes nothing for `no data`.

The report has one row per objective, those with the least budget left first and then by name:

```markdown
# Service level objectives

| SLO | Service | Objective | Measured | Budget left | Runs out in | Decision |
| --- | --- | --- | --- | --- | --- | --- |
| checkout | shop | 99.9% | 99.93% | 30.0% | 2.1 days | careful |
| search | web | 99% | - | - | - | no data |

## Excluded time

- checkout: 40 minutes, by ana: agreed maintenance
```

`Measured` has 2 decimals, the other numbers 1, and a value that does not exist is `-`. The second part is there only if an exclusion touches the window of an
objective, with the objectives in the order of the table. A `|` in a text from people is written `\|`, and a line break as a space, so that it cannot break the
table.

> [!NOTE]
> `no data` blocks the gate on purpose. If the pipeline that counts requests is broken, you do not know whether you may release, and a gate that says
> "yes" when it knows nothing will do so on the worst day.
