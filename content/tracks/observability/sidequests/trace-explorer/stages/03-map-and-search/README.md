You have ten thousand traces. Two questions come before opening one: how are the services connected, and which traces are worth your time?

**`service_map(traces)`** gets a list of traces. A **call** is a span whose parent is in the same trace and belongs to **another** service. It returns
one dict per pair of services, sorted by `from` and then `to`:

```python
{"from": "shop", "to": "bank", "calls": 120, "errors": 3, "p95_ms": 212.5}
```

`errors` and `p95_ms` (nearest rank, 3 decimals) come from the spans of the service that **was called**.

**`search(traces, service=None, name=None, min_ms=0, error=None, where=None)`** gets the dict that `load` returns, and gives back the ids of the
matching traces, the longest trace first and then by id. The duration of a trace goes from its first start to its last end. A trace matches if
**one span** meets **all** the conditions:

- `service` and `name` are equal to those given;
- it took at least `min_ms`;
- `error` is `True` for spans with an error, `False` for spans without;
- `where` is a dict of attributes: the span has all of them, with these values.

> [!IMPORTANT]
> All conditions on the same span. "The bank was slow" is one slow span of the bank. A trace with a quick call to the bank and a slow query
> somewhere else does not match, and a search that returns it sends people to the wrong team.
