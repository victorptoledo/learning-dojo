Build the incident timeline and its numbers.

| Name | Does |
| --- | --- |
| `to_utc(stamp, source)` | an ISO timestamp as an aware UTC `datetime`: a stamp without an offset is in the source's `utc_offset` (hours); then the source's `skew` (seconds its clock runs ahead) is subtracted |
| `timeline(events, sources)` | `(utc, source, message)` tuples, UTC written as `YYYY-MM-DDTHH:MM:SSZ`, sorted, exact duplicates removed; an event from a source not in `sources` is a `ValueError` |
| `response_metrics(phases)` | `{"time_to_detect", "time_to_contain", "time_to_recover"}` in whole minutes, from the `compromise`, `detected`, `contained` and `recovered` timestamps; `None` when either end is missing |
| `custody(data, collected_by, at)` | `{"sha256", "size", "collected_by", "at"}` for a piece of evidence |
| `verify_custody(record, data)` | `True` when the data still has that hash and size |

Events are `{"source", "time", "message"}`; sources map a name to `{"utc_offset", "skew"}`.

> [!WARNING]
> A laptop clock 90 seconds fast puts its events before the firewall's: without correction
> the timeline says the payload ran before the attacker connected.
