# What Java 17 Lacks Next to 25

The phases of this track teach Java 25, and much of that code does not compile on 17. Most of
the gap is Java 21: patterns in `switch`, record patterns, virtual threads and sequenced
collections, all of which change how everyday code looks. This lesson shows the Java 17 way
for each, then lists what 22 to 25 added. It relies on the previous lesson.

To stay inside Java 17 with a newer JDK, compile with `--release 17`
(`<maven.compiler.release>17</maven.compiler.release>`), which rejects newer syntax and API.

## Java 18 to 21

| Feature | Final in | On Java 17 |
| --- | --- | --- |
| UTF-8 by default for files and text (JEP 400) | 18 | Default charset of the platform: name it, `Files.readString(path, UTF_8)` |
| `jwebserver` and `@snippet` in Javadoc (JEPs 408, 413) | 18 | Not available |
| Pattern matching for `switch` (JEP 441) | 21 | An `if`/`else if` chain of `instanceof` patterns |
| Record patterns (JEP 440) | 21 | A type pattern and the accessors |
| Virtual threads (JEP 444) | 21 | A bounded pool of platform threads, or `CompletableFuture` |
| Sequenced collections (JEP 431) | 21 | `get(0)`, `get(size() - 1)`, `Deque` methods, a reversed copy |
| `Math.clamp`, `StringBuilder.repeat` | 21 | `Math.max(min, Math.min(max, value))`, a loop |

### Switch and record patterns

```java
// Java 21+
static String describe(Event event) {
    return switch (event) {
        case Deposit(var account, var cents) -> account + " +" + cents;
        case Withdrawal(var account, var cents) -> account + " -" + cents;
    };
}

// Java 17
static String describe(Event event) {
    if (event instanceof Deposit d) {
        return d.account() + " +" + d.cents();
    } else if (event instanceof Withdrawal w) {
        return w.account() + " -" + w.cents();
    }
    throw new IllegalArgumentException("unknown event " + event);
}
```

The Java 21 switch is checked: a new record in the `permits` list breaks the build until
it is handled. The Java 17 chain compiles either way and fails at run time, so keep the
`throw` and a test that walks every permitted type.

### Sequenced collections

```java
// Java 21+
Event newest = events.getLast();
List<Event> newestFirst = events.reversed();

// Java 17
Event newest = events.get(events.size() - 1);   // IndexOutOfBoundsException when empty
List<Event> newestFirst = new ArrayList<>(events);
Collections.reverse(newestFirst);               // a copy, not a view
```

### Without virtual threads

On 17 each blocking task holds an operating-system thread, so concurrency is limited by the
pool: `Executors.newFixedThreadPool(n)` with `n` sized to the work, or asynchronous chains with
`CompletableFuture.supplyAsync(task, executor)`. A pool that is too small queues requests while
the CPU is idle; one that is too large wastes memory. Virtual threads remove that trade-off,
which is the main reason services move from 17 to 21.

## Java 22 to 25

Everything Java 21 lacks next to 25 is also missing on 17: unnamed variables `_` (22), the
Foreign Function & Memory API (22), Markdown documentation comments (23), stream gatherers
(24), synchronized without pinning (24), scoped values, module imports, compact source files
and flexible constructor bodies (25). The Java 21 folder's lesson
"What Java 21 Lacks Next to 25" shows each one with its replacement.

## Further reading

- [JDK 18](https://openjdk.org/projects/jdk/18/), [19](https://openjdk.org/projects/jdk/19/),
  [20](https://openjdk.org/projects/jdk/20/) and [21](https://openjdk.org/projects/jdk/21/) JEP lists
- [JEP 441: Pattern Matching for switch](https://openjdk.org/jeps/441)
- [JEP 400: UTF-8 by Default](https://openjdk.org/jeps/400)
