Make `python traces.py COMMAND ... FILE ...` work. A file holds **one** OTLP JSON document, or one per **line**, as the Collector's file exporter
writes them. Broken lines are skipped, and counted on standard error: `traces: skipped 2 broken lines`.

| Command | Prints |
| --- | --- |
| `list [--service S] [--name N] [--min-ms MS] [--error] [--where KEY=VALUE]... FILE...` | one line per trace that `search` finds, in its order, starting with the trace id, and with the duration, the number of spans, and `service: name` of its first root |
| `map FILE...` | `shop -> bank: 2 calls, 1 errors, p95 70.0 ms` for each row of `service_map` |
| `show TRACE FILE...` | a waterfall |
| `html TRACE [-o FILE] FILE...` | writes a page (by default `trace.html`) |

- `--where` compares values **as text**: `--where tries=2` finds the number and the text.
- `TRACE` may be the first characters of an id, in upper or lower case, if they fit exactly one trace.
- Exit codes: **0** if it worked, **1** if `list` found nothing, **2** for a file that cannot be read, a trace that is unknown or not unique, or a wrong
  option, with a message on standard error and no traceback.

## The waterfall

One line per span, in the order of `tree`. It starts with a bar of 40 characters between `|`, for the time from the first start to the last end of
the trace. Each character stands for a fortieth of that time: `#` if the span is on the **critical path** during some of it, otherwise `-` if the span
is running, and otherwise a space. After the bar come the duration in milliseconds with one decimal, `!` if there was an error, and `service: name`,
indented by the depth:

```text
|########------------------------########|    100.0 ms   shop: pay
|        ######################          |     70.0 ms !   bank: charge
```

## The page

One HTML file that works from a disk and in an email: no scripts, and nothing loaded from elsewhere. For each span there is an element with
`data-span="<span id>"` that contains `service: name`, the duration, and a bar placed with `left:…%` and `width:…%` in its `style`. The rest of the design
is yours.

> [!WARNING]
> Names and attributes in a trace come from requests, that is, from strangers. Escape everything that you write into the page: a span called
> `<script>…` must be shown, and not run.
