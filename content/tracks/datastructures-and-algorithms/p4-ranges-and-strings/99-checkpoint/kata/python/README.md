# Log Index (Python)

An incident tool keeps a log that grows all day and whose lines are sometimes rewritten (a
redaction, a late correction). Operators **watch** patterns such as `ERROR` or `user=42`, and
ask range questions over line numbers: how many matches between line 120,000 and line 180,000,
where is the next line with a match, and which line of a range has the most.

```python
log = LogIndex()
log.watch("ERROR")
log.append("09:00 INFO start")  # line 0
log.append("09:01 ERROR disk ERROR retry")  # line 1
log.append("09:02 INFO ok")  # line 2
log.append("09:03 ERROR net")  # line 3
log.watch("aa")  # counts the lines already there too
log.append("aaaa")  # line 4: "aa" occurs 3 times
log.count("ERROR", 0, 5)  # 3
log.count("aa", 0, 5)  # 3
log.first_line_with("ERROR", 2)  # 3
log.busiest_line("ERROR", 0, 5)  # 1
log[1] = "09:01 INFO fixed"
log.busiest_line("ERROR", 0, 5)  # 3
```

## What to write

| Method | Does |
| --- | --- |
| `watch(pattern)` | starts counting a non-empty pattern in every line, the lines already there included; watching it again does nothing |
| `append(line)` | adds a line at the end and returns its number (0, 1, 2, …) |
| `log[number] = line` | replaces the text of an existing line |
| `len(log)`, `log[number]` | the number of lines, the text of a line |
| `count(pattern, start, stop)` | the occurrences of a watched pattern in the lines `[start, stop)`; occurrences **overlap** (`aa` occurs 3 times in `aaaa`) and never cross a line |
| `first_line_with(pattern, start)` | the first line at or after `start` with at least one occurrence, or -1 |
| `busiest_line(pattern, start, stop)` | the line of `[start, stop)` with the most occurrences, the **first** one on ties |

## Errors

- An empty pattern in `watch`, a pattern that is not watched in a question, an empty range in
  `busiest_line`, and a line that contains a line break (`"\n"`) raise `ValueError`.
- A line number outside the log, or a range with `start < 0`, `stop > len(log)` or
  `start > stop`, raises `IndexError` (`start` may equal `len(log)` in `first_line_with`). A
  negative number is an error too: it does not count from the end.
- A refused `append` or replacement changes nothing.

## How it is graded

This is the integration kata of the Range Queries and Strings phase. The hidden tests compare
every answer with a slow model through thousands of random appends, replacements and late
watches, then time:

- 30,000 rounds of `count` and `busiest_line` over most of 60,000 lines, with a replacement
  every third round (a loop over the range is too slow);
- 20,000 `first_line_with` calls on 50,000 lines where only the last line matches (a scan is
  too slow);
- a line of 1,500,000 `a`s against `a…a` and `a…ab` of 500,000 characters (restarting the
  search at every position is O(n · m), even with `str.find`);
- 200,000 appends (rebuilding the trees on every append is too slow: grow them by doubling).

> Tip: each watched pattern needs its KMP prefix function, an array of counts per line, a
> Fenwick tree over the counts and a segment tree of positions over the same counts. When the
> log outgrows them, double the capacity and rebuild both trees in O(n).
