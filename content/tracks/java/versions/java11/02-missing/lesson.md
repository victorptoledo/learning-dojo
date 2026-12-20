# What Java 11 Lacks Next to Java 17

Java 17 (September 2021) is the long-term support release after 11, and the first that the
phases of this track rely on for the modern syntax. A project that builds with
`<maven.compiler.release>11</maven.compiler.release>` cannot use what Java 12 to 17 made final.
This lesson lists what is missing and the Java 11 way to write each. It relies on the previous
lesson and on Records (Fundamentals).

## Records

A record (16) is a final class whose fields, constructor, accessors, `equals`, `hashCode` and
`toString` the compiler writes. On Java 11 you write them:

```java
public final class Money {
    private final long cents;
    private final String currency;

    public Money(long cents, String currency) {
        this.cents = cents;
        this.currency = Objects.requireNonNull(currency);
    }

    public long cents() { return cents; }
    public String currency() { return currency; }

    @Override public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof Money)) return false;
        Money other = (Money) o;
        return cents == other.cents && currency.equals(other.currency);
    }
    @Override public int hashCode() { return Objects.hash(cents, currency); }
    @Override public String toString() { return "Money[cents=" + cents + ", currency=" + currency + "]"; }
}
```

## Language

| Java 12 to 17 | Since | On Java 11 |
| --- | --- | --- |
| Switch expressions, `case A, B ->`, `yield` | 14 | A `switch` statement with `return` or `break` in each case, and a `default` that throws |
| Text blocks, `"""` | 15 | Concatenation with `"\n"`, or `String.join("\n", ...)` |
| `if (shape instanceof Circle c)` | 16 | `if (shape instanceof Circle) { Circle c = (Circle) shape; ... }` |
| Records | 16 | A final class, as above |
| Sealed classes, `permits` | 17 | A package-private constructor, and a comment |

## Library

| Java 12 to 17 | Since | On Java 11 |
| --- | --- | --- |
| `stream.toList()` | 16 | `collect(Collectors.toUnmodifiableList())` (which rejects `null`) |
| `"%d items".formatted(n)` | 15 | `String.format("%d items", n)` |
| `s.indent(2)`, `s.transform(f)`, `stripIndent` | 12, 15 | Loops over `lines()` |
| `Collectors.teeing` | 12 | Two passes, or a custom collector |
| `HexFormat` | 17 | `String.format("%02x", b)` in a loop |
| `RandomGenerator`, new random algorithms | 17 | `java.util.Random`, `SplittableRandom` |

## Run time

- **Helpful NullPointerException messages** (14, on by default from 15) name the null part:
  `Cannot invoke "String.length()" because "user.name" is null`. Java 11 says only where.
- ZGC (15) and Shenandoah (15) are production-ready on 17; on 11 they are experimental.
- `jpackage` (16) builds native installers.

## Further reading

- [JDK 17 features](https://openjdk.org/projects/jdk/17/)
- [JEP 395: Records](https://openjdk.org/jeps/395)
- [JEP 361: Switch Expressions](https://openjdk.org/jeps/361)
