Server metrics say nothing about a button that throws in Safari. The browser sends error reports
and Web Vitals beacons; make them useful. Minified code reports `app.min.js:1:4821`, so start
with the source map that the build produced.

**Source maps** (version 3). `mappings` lists, for each generated line (separated by `;`), the
segments (separated by `,`). Each segment is base64 VLQ:

| Function | Does |
| --- | --- |
| `decodeVlq(text)` | the numbers in a VLQ string. Each base64 digit carries 5 bits, least significant first, and the 6th bit (32) means more digits follow. In the result the lowest bit is the sign. An invalid digit, or a value cut off, is an `Error` |
| `parseMappings(mappings)` | one list of `Segment`s per generated line. A segment has 1, 4 or 5 values (any other count is an `Error`): column, then source index, source line, source column, then name index. Every value is **relative** to the previous segment's, and the column restarts at 0 on every line. Skip 1-value segments |
| `originalPosition(map, line, column)` | for a 1-based line and column of the minified file, the last segment of that line at or before the column: `{ source, line, column, name }`, 1-based, `name` `null` without one; `null` when none |

**Errors**:

- `symbolicate(stack, maps)` rewrites each stack frame, `at fn (url:line:column)` or
  `at url:line:column`, whose url has a map. The result is `at name (source:line:column)`, using
  the mapped name, else the frame's own, else `<anonymous>`. Other lines stay as they are.
- `fingerprint(report, maps)` is the message, with quoted text replaced by `<s>` and numbers by
  `<n>`, then ` @ ` and the first symbolicated frame without its `at `. With no frame, it ends
  in `<no frame>`.
- `groupErrors(reports, maps)` returns `{ fingerprint, count, releases, pages }` groups, the
  lists sorted. The most frequent group comes first, then groups by fingerprint.

**Web Vitals**: `vitals(beacons)` returns one row per page, device and metric:

- `p75` is the nearest-rank 75th percentile.
- `rating` is `good` up to the first number in `THRESHOLDS`, `needs-improvement` up to the
  second, and `poor` above it.
- `samples` is the number of beacons.
- Rows are sorted by page, device, then LCP, INP, CLS.

> [!NOTE]
> Upload source maps to your error service, not to your public site: they hold your source. And
> report the 75th percentile, as Google does: the median hides the slow phones that need you.
