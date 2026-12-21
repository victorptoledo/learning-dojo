# What Java 17 Added over 11

Java 17 (September 2021) is the long-term support release after 11, and the baseline of many
codebases still in production. Between 11 and 17 came five short releases (12 to 16); their
final features are all in 17. This lesson lists them with Java 11 code next to the Java 17
version. It relies on the Fundamentals phase, which teaches records, sealed types and switch
expressions as Java 25 writes them.

## Final in Java 12 to 17

| JEP | Feature | Final in |
| --- | --- | --- |
| 361 | Switch expressions | 14 |
| 358 | Helpful `NullPointerException` messages | 14 |
| 378 | Text blocks | 15 |
| 377, 379 | ZGC and Shenandoah ready for production | 15 |
| 395 | Records | 16 |
| 394 | Pattern matching for `instanceof` | 16 |
| 392 | `jpackage`, the packaging tool | 16 |
| 409 | Sealed classes | 17 |
| 403 | Strongly encapsulate JDK internals | 17 |
| 356 | Enhanced pseudo-random number generators | 17 |

## Switch expressions (JEP 361)

```java
// Java 11: a statement, fall-through, and a variable assigned in every branch
String label;
switch (status) {
    case NEW:
    case OPEN:
        label = "active";
        break;
    case CLOSED:
        label = "done";
        break;
    default:
        throw new IllegalStateException();
}

// Java 17: an expression, arrow labels, no fall-through
String label = switch (status) {
    case NEW, OPEN -> "active";
    case CLOSED -> "done";
};
```

A switch expression over an enum must cover every constant (or have a `default`), so adding
a constant breaks the build where it is not handled. A branch that needs several statements
ends with `yield value;`.

## Text blocks (JEP 378)

```java
String sql = """
        SELECT id, name
        FROM customer
        WHERE status = ?
        """;
```

The indentation common to all lines, measured from the closing `"""`, is removed. Java 15
also added `String.formatted`, `stripIndent` and `translateEscapes`.

## Records (JEP 395)

```java
record Customer(long id, String name) {
    Customer {
        Objects.requireNonNull(name);   // compact constructor: validation only
    }
}
```

One line gives the constructor, the accessors `id()` and `name()`, `equals`, `hashCode` and
`toString`. Accessors are not `getId()`, so libraries that look for JavaBean getters (older
Jackson or JSP versions) need a release that knows records.

## Pattern matching for instanceof (JEP 394) and sealed classes (JEP 409)

```java
// Java 11
if (shape instanceof Circle) {
    Circle c = (Circle) shape;
    return Math.PI * c.radius() * c.radius();
}

// Java 17
if (shape instanceof Circle c) {
    return Math.PI * c.radius() * c.radius();
}
```

A sealed interface lists the classes that may implement it:
`sealed interface Shape permits Circle, Square {}`. On Java 17 the compiler knows the list,
but `switch` cannot use it yet: patterns in `switch` were a preview in 17 and became final in
21. Java 17 code over a sealed type is therefore an `if`/`else if` chain of `instanceof`
patterns, ending in a `throw` the compiler cannot prove unreachable.

## Smaller API additions

| Method | Since |
| --- | --- |
| `String.indent`, `String.transform` | 12 |
| `Collectors.teeing` (two collectors, then merge) | 12 |
| `String.formatted`, `stripIndent`, `translateEscapes` | 15 |
| `Stream.toList()` (an unmodifiable list) | 16 |
| `Stream.mapMulti` | 16 |
| `RandomGenerator` and `RandomGeneratorFactory` | 17 |

## Removed or closed between 11 and 17

These are what break Java 11 code when it first runs on 17:

- **JDK internals are encapsulated** (JEP 396 by default in 16, JEP 403 strictly in 17):
  reflection into `sun.*` and the private fields of `java.*` classes fails with
  `InaccessibleObjectException` unless the application opens the package with
  `--add-opens`. `sun.misc.Unsafe` is still reachable.
- **Nashorn**, the JavaScript engine, was removed (JEP 372, Java 15).
- **The CMS garbage collector** was removed (JEP 363, Java 14): `-XX:+UseConcMarkSweepGC` no
  longer selects it and must leave the start scripts (Java 25 refuses to start with it).
- **Pack200** (JEP 367) and **RMI activation** (JEP 407) were removed; the experimental AOT
  and Graal JIT compilers were removed from the JDK (JEP 410).
- **Deprecated for removal:** the Security Manager (JEP 411) and the Applet API (JEP 398).

## Previews and incubators in Java 17

Pattern matching for `switch` (JEP 406, final in 21), the Foreign Function & Memory API (JEP
412, incubator; final in 22) and the Vector API (JEP 414, still an incubator in 25). None
belongs in production code on 17.

## Further reading

- [JDK 17 project page and JEP list](https://openjdk.org/projects/jdk/17/), and those of
  [14](https://openjdk.org/projects/jdk/14/), [15](https://openjdk.org/projects/jdk/15/) and
  [16](https://openjdk.org/projects/jdk/16/)
- [JEP 395: Records](https://openjdk.org/jeps/395)
- [JEP 409: Sealed Classes](https://openjdk.org/jeps/409)
- [JEP 403: Strongly Encapsulate JDK Internals](https://openjdk.org/jeps/403)
