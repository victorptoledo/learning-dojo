A trace with 300 spans took 2 seconds. Most of the spans ran next to something slower: make them twice as fast, and the request still takes 2
seconds. The **critical path** is the rest: for each moment, the one span whose work the answer was waiting for.

**`critical_path(spans)`** returns a list of `(span, start, end)`, in order of time. Start at the **longest root** and go **backwards** from its end:

1. You are at a moment `t` in a span. Among its children that ended at `t` or before, take the one that **ended last**.
2. From the end of that child to `t`, the span itself was working: that is a segment of the span.
3. The child is what the span was waiting for. The time from its start to its end belongs to the child, and is divided in the same way.
4. Continue in the span with `t` at the **start** of that child. A sibling that was still running then cannot have been what the child waited
   for, so it is not on the path.
5. With no children left, the time from the start of the span to `t` is a segment of the span.

```text
a |####------------------------####|      a: 0–2 and 14–16
b |    ----------              |          not on the path: c began before b ended
c |  ##########################|          c: 2–14
```

- A child that ends **after** its parent does not hold up the parent: it is asynchronous work, so ignore it.
- A child that starts before its parent, because of clocks that differ, counts from the start of the parent.
- When two children end at the same time, take the one with the larger span id. Ignore children of length 0, and
  leave out segments of length 0.
- The segments touch each other, and together are exactly as long as the root. No spans, no path.

**`blame(traces)`** gets a list of traces (lists of spans) and adds up the critical paths by operation: a list of dicts with `service`, `name`, `ms`
(3 decimals) and `share` of the total (3 decimals), the largest first, and then by service and name.

> [!NOTE]
> `blame` over a hundred slow traces answers "what should we make faster?" better than any single trace does. What it cannot tell you is by
> how much: once you fix the first, another branch becomes the critical one.
