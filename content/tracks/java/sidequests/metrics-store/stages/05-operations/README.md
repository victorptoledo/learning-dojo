Make the store observable, and keep it bounded.

**Flight Recorder events.** Every `range` and `downsample` of an existing series commits one
JFR event named `dojo.tsdb.Query` (`@Name`), a subclass of `jdk.jfr.Event` with these fields:

| Field | Type | Holds |
| --- | --- | --- |
| `series` | String | the series name |
| `kind` | String | `"range"` or `"downsample"` |
| `from`, `to` | long | the arguments |
| `chunksScanned` | int | the chunks decoded |
| `pointsScanned` | int | the points decoded |
| `returned` | int | the points passed on (`range`) or the buckets (`downsample`) |

Call `begin()` before the work and `end()` after it, and fill the fields only when
`shouldCommit()` says a recording wants the event: with no recording running the event costs
almost nothing. Run the service with `-XX:StartFlightRecording` and open the file in JDK
Mission Control to see which queries decode too much.

**Retention.** `public long retain(long cutoff)` drops, in every series, the whole chunks
whose last time is before `cutoff`, oldest first, and returns how many points it dropped.
The last chunk of a series always stays, so the series keeps its last time and late points
are still rejected.
