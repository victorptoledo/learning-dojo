`load(documents)` gets a list of OTLP JSON documents, already parsed, and returns a dict from trace id to the list of its `Span`s, sorted by
start and then by span id. The spans of one trace may be spread over several documents, since each service sends its own.

```json
{"resourceSpans": [{"resource": {"attributes": [{"key": "service.name", "value": {"stringValue": "shop"}}]},
  "scopeSpans": [{"spans": [{"traceId": "5B8E…", "spanId": "EEE1…", "parentSpanId": "", "name": "POST /pay", "kind": 2,
    "startTimeUnixNano": "1796119200000000000", "endTimeUnixNano": "1796119200250000000",
    "attributes": [{"key": "http.response.status_code", "value": {"intValue": "502"}}], "status": {"code": 2}}]}]}]}
```

- **Ids** become lower case. A missing or empty `parentSpanId` is `None`.
- **Service** is the `service.name` of the resource, or `unknown_service`.
- **Times** stay whole nanoseconds, as `int`. In JSON they are strings, because a JavaScript number cannot hold them exactly.
- **Kind:** 1 to 5 are `internal`, `server`, `client`, `producer` and `consumer`; 0 or missing is `internal`.
- **Error** is true for the status code 2. Any other status, or none, is no error.
- **Attributes** become a plain dict: `stringValue`, `boolValue`, `intValue` (a string in JSON, an `int` for you), `doubleValue` (a `float`),
  `arrayValue` with `values` (a list) and `kvlistValue` with `values` (a dict).
- **Duplicates:** exporters send again when an answer gets lost, so the same span can arrive twice. Keep the first.
- Any of the lists, and `resource`, `attributes`, `status` and `name` (`""`), may be missing.

`tree(spans)` returns `(depth, span)` for all spans of one trace, each parent before its children, and siblings by start and then by span id. A
span whose parent is not among the spans is shown as a root: with sampling or a crash, that happens every day, and the rest of the evidence
must not disappear with it.

> [!TIP]
> Traces with a few thousand levels exist, for example from a loop that calls itself through a queue. Use a stack of your own instead of
> recursion.
