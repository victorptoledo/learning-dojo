# Allocation Budget

A metrics agent receives 200,000 StatsD lines a second. Its GC log shows a young collection
every few hundred milliseconds, and its heap grows all day until the container is OOM-killed. A
profiler (Java Flight Recorder) points at two classes. Fix them without changing their public
API.

## 1. `MetricParser`: no garbage on the hot path

`parse(line, sink)` reads one line `name:value|type` and calls
`sink.accept(line, nameStart, nameEnd, value, type)`; the name is `line[nameStart, nameEnd)`, so
it never has to be copied into a new `String`.

- `name`: one or more of `a-z`, `0-9`, `.` and `_`.
- `value`: an optional `-`, then one or more digits, fitting a `long` (no `+`, no decimals).
- `type`: exactly one of `c` (counter), `g` (gauge) or `t` (timer), and nothing after it.

A malformed line returns `false` and adds one to `rejected()`; the sink is not called.

The current version is correct but allocates on every line: a `String`, a regular expression,
a `String[]`, more `String`s, a boxed `Long` and sometimes an exception. The hidden test warms the
parser up, parses 512,000 lines and reads the bytes the thread allocated with
`com.sun.management.ThreadMXBean`: the budget is **zero** bytes per line (under 8, for noise).
Parse the characters yourself with `charAt` and build the number digit by digit, checking for
overflow before it happens.

## 2. `PriceFeed`: two leaks

- `subscribe(listener)` returns an `AutoCloseable`. After `close()` the listener must receive
  nothing more and must not stay reachable from the feed, so the garbage collector can free it
  and everything it captured. Closing twice does nothing more. When the same listener is
  subscribed twice, each `close()` removes **its own** subscription only.
- `history()` returns the most recent prices, oldest first, and never more than
  `PriceFeed.HISTORY` (1,000). Today it keeps every price ever published.

`MetricSink` and `Price` are given; do not change them.

There is 1 test in `src/test/java` and 9 hidden ones.
