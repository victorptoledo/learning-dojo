# Log Index (C#)

An incident tool keeps a log that grows all day and whose lines are sometimes rewritten (a
redaction, a late correction). Operators **watch** patterns such as `ERROR` or `user=42`, and
ask range questions over line numbers: how many matches between line 120,000 and line 180,000,
where is the next line with a match, and which line of a range has the most.

```csharp
var log = new LogIndex();
log.Watch("ERROR");
log.Append("09:00 INFO start");                // line 0
log.Append("09:01 ERROR disk ERROR retry");    // line 1
log.Append("09:02 INFO ok");                   // line 2
log.Append("09:03 ERROR net");                 // line 3
log.Watch("aa");                               // counts the lines already there too
log.Append("aaaa");                            // line 4: "aa" occurs 3 times
log.Count("ERROR", 0, 5);        // 3
log.Count("aa", 0, 5);           // 3
log.FirstLineWith("ERROR", 2);   // 3
log.BusiestLine("ERROR", 0, 5);  // 1
log[1] = "09:01 INFO fixed";
log.BusiestLine("ERROR", 0, 5);  // 3
```

## What to write

| Method | Does |
| --- | --- |
| `Watch(pattern)` | starts counting a non-empty pattern in every line, the lines already there included; watching it again does nothing |
| `Append(line)` | adds a line at the end and returns its number (0, 1, 2, …) |
| `log[number] = line` | replaces the text of an existing line |
| `Lines`, `log[number]` | the number of lines, the text of a line |
| `Count(pattern, from, to)` | the occurrences of a watched pattern in the lines `[from, to)`; occurrences **overlap** (`aa` occurs 3 times in `aaaa`) and never cross a line |
| `FirstLineWith(pattern, from)` | the first line at or after `from` with at least one occurrence, or -1 |
| `BusiestLine(pattern, from, to)` | the line of `[from, to)` with the most occurrences, the **first** one on ties |

## Errors

- A `null` or empty pattern in `Watch`, a pattern that is not watched in a question, an empty
  range in `BusiestLine`, and a line that is `null` or contains a line break (`'\n'`) throw
  `ArgumentException` (or a subclass).
- A line number outside the log, or a range with `from < 0`, `to > Lines` or `from > to`,
  throws `ArgumentOutOfRangeException` (`from` may equal `Lines` in `FirstLineWith`).
- A refused `Append` or replacement changes nothing.

## How it is graded

This is the integration kata of the Range Queries and Strings phase. The hidden tests compare
every answer with a slow model through thousands of random appends, replacements and late
watches, then time:

- 300,000 rounds of `Count` and `BusiestLine` over most of 200,000 lines, with a replacement
  every third round (a loop over the range is too slow);
- 200,000 `FirstLineWith` calls on 300,000 lines where only the last line matches (a scan is
  too slow);
- a line of 4,000,000 `a`s against `a…a` and `a…ab` of 1,000,000 characters (restarting the
  search at every position is O(n · m), even with `IndexOf`);
- a million appends (rebuilding the trees on every append is too slow: grow them by doubling).

> Tip: each watched pattern needs its KMP prefix function, an array of counts per line, a
> Fenwick tree over the counts and a segment tree of positions over the same counts. When the
> log outgrows them, double the capacity and rebuild both trees in O(n).
