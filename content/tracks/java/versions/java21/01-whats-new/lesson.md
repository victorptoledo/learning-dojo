# What Java 21 Added over 17

Java 21 (September 2023) is the long-term support release after Java 17. Many teams moved
straight from 17 to 21, so code written for 21 is common in production. This lesson lists
what 21 made final over 17 and shows each change on Java 17 code. It relies on the
Fundamentals phase (records, sealed types and pattern matching), and points to the phases
that teach each topic in depth.

The features of each release are proposed and tracked as **JEPs** (JDK Enhancement
Proposals). A feature can be a **preview** (complete, but it may still change; it needs
`--enable-preview`), an **incubator** (an API in a `jdk.incubator` module) or **final**.
Only final features belong in production code.

## Final in Java 21

| JEP | Feature | Taught in |
| --- | --- | --- |
| 441 | Pattern matching for `switch` | Fundamentals |
| 440 | Record patterns | Fundamentals |
| 444 | Virtual threads | Advanced |
| 431 | Sequenced collections | Fundamentals |
| 439 | Generational ZGC (opt-in in 21) | Mastery |
| 452 | Key encapsulation mechanism (KEM) API | (not in the track) |

Java 18 to 20 were short releases with no long-term support; everything they finished is
also in 21. Among them: UTF-8 by default for the file and text APIs (JEP 400, Java 18),
the `jwebserver` simple web server (JEP 408, Java 18) and code snippets in Javadoc with
`@snippet` (JEP 413, Java 18).

## Pattern matching for switch (JEP 441)

Java 17 had patterns only in `instanceof`. A type test with several branches was an
if/else chain, and the compiler could not tell you when a branch was missing:

```java
// Java 17
static double area(Shape shape) {
    if (shape instanceof Circle c) {
        return Math.PI * c.radius() * c.radius();
    } else if (shape instanceof Square s) {
        return s.side() * s.side();
    } else {
        throw new IllegalArgumentException("unknown shape " + shape);
    }
}
```

Java 21 lets `case` take a pattern, add a guard with `when`, and match `null`:

```java
// Java 21
static double area(Shape shape) {
    return switch (shape) {
        case Circle c -> Math.PI * c.radius() * c.radius();
        case Square s when s.side() == 0 -> 0;
        case Square s -> s.side() * s.side();
    };
}
```

When `Shape` is a sealed interface, the switch is **exhaustive** without a `default`: if
someone adds `Triangle` to the `permits` list, every switch that forgets it stops
compiling. Without `case null`, a `switch` still throws `NullPointerException` for `null`,
as before. Since 21 a `case` may also name a qualified enum constant, such as
`case Color.RED`, when the switch is over an interface that enums implement.

## Record patterns (JEP 440)

A record pattern takes a record apart in the match itself, and patterns nest:

```java
record Point(int x, int y) {}
record Line(Point from, Point to) {}

static boolean isVertical(Object o) {
    return o instanceof Line(Point(var x1, var y1), Point(var x2, var y2)) && x1 == x2;
}
```

In Java 17 the same check needs a type test and four accessor calls. Record patterns work
in `instanceof` and in `switch`. A preview of Java 20 also allowed them in the header of an
enhanced `for`; that part was dropped and is not in Java 21.

## Virtual threads (JEP 444)

Cheap threads managed by the JVM, so blocking code scales to thousands of concurrent
tasks: `Thread.ofVirtual()`, `Thread.startVirtualThread` and
`Executors.newVirtualThreadPerTaskExecutor()`. The Advanced phase teaches them. On Java 21
one rule matters more than on later releases: a virtual thread that blocks **inside a
`synchronized` block or method stays pinned** to its carrier thread, so code that does I/O
under a lock should use `ReentrantLock` instead. Java 24 removed this limit (next lesson).

## Sequenced collections (JEP 431)

Three new interfaces give every ordered collection the same methods for both ends:
`SequencedCollection` (implemented by `List`, `Deque`, `LinkedHashSet` and `SortedSet`),
`SequencedSet` and `SequencedMap` (`LinkedHashMap`, `SortedMap`).

```java
// Java 17
String last = list.get(list.size() - 1);
String newest = deque.peekLast();
List<String> backwards = new ArrayList<>(list);
Collections.reverse(backwards);

// Java 21
String last = list.getLast();
String newest = deque.getLast();
List<String> backwards = list.reversed();   // a view, not a copy
```

`getFirst` and `getLast` throw `NoSuchElementException` on an empty collection, and
`reversed()` returns a view, so changes to the original show through it. Maps gain
`firstEntry`, `lastEntry`, `pollFirstEntry`, `putFirst`, `putLast` and `reversed`.

## Smaller API additions

These are marked "Since 21" in the API documentation:

| Method | What it does |
| --- | --- |
| `Math.clamp(value, min, max)` | Limits a value to a range |
| `StringBuilder.repeat(cs, count)` | Appends a text `count` times |
| `String.indexOf(ch, begin, end)` | Searches only inside a range |
| `String.splitWithDelimiters(regex, limit)` | Splits and keeps the delimiters |
| `Character.isEmoji(codePoint)` | Emoji properties of a code point |
| `HttpClient.close()` | `HttpClient` is now `AutoCloseable` |

## The runtime

- **Generational ZGC** (JEP 439): ZGC can keep young and old objects apart, which cuts the
  cost of collecting short-lived objects. In 21 you ask for it with
  `-XX:+UseZGC -XX:+ZGenerational`; it became the only mode later.
- **Dynamic agents** (JEP 451): loading a Java agent into a running JVM now prints a
  warning. Tools that attach at run time (Mockito's inline mock maker is the common case)
  should be loaded with `-javaagent` at startup, or allowed with
  `-XX:+EnableDynamicAgentLoading`.
- **Windows 32-bit x86** is deprecated for removal (JEP 449).

## Previews and incubators in Java 21

None of these belong in production code on Java 21:

| JEP | Feature | What happened next |
| --- | --- | --- |
| 430 | String templates | Withdrawn after a second preview in 22; never final |
| 443 | Unnamed patterns and variables (`_`) | Final in 22 (JEP 456) |
| 445 | Unnamed classes and instance main methods | Final in 25 as compact source files (JEP 512) |
| 446 | Scoped values | Final in 25 (JEP 506) |
| 453 | Structured concurrency | Still a preview in 25 |
| 442 | Foreign Function & Memory API | Final in 22 (JEP 454) |
| 448 | Vector API (incubator) | Still an incubator in 25 |

## Further reading

- [JDK 21 project page and JEP list](https://openjdk.org/projects/jdk/21/)
- [JEP 441: Pattern Matching for switch](https://openjdk.org/jeps/441)
- [JEP 440: Record Patterns](https://openjdk.org/jeps/440)
- [JEP 431: Sequenced Collections](https://openjdk.org/jeps/431)
- [Oracle: Significant changes in JDK 21](https://docs.oracle.com/en/java/javase/21/migrate/significant-changes-jdk-release.html)
