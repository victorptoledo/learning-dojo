# What Java 21 Lacks Next to 25

The phases of this track teach Java 25. If your project is on Java 21, some of that code
does not compile, and a few runtime behaviours differ. This lesson lists what became final
in Java 22, 23, 24 and 25, and for each feature shows how to write the same thing on 21.
It relies on the previous lesson and on Streams (Intermediate).

The safest way to stay inside Java 21 while using a newer JDK is the `--release` flag:
`javac --release 21` (in Maven, `<maven.compiler.release>21</maven.compiler.release>`)
rejects both the newer language features and the newer API. `-source 21` alone does not
check the API.

## Language

| Feature | Final in | On Java 21 |
| --- | --- | --- |
| Unnamed variables and patterns, `_` | 22 (JEP 456) | Name the variable (`ignored`, `e`) |
| Markdown documentation comments, `///` | 23 (JEP 467) | HTML in `/** ... */` |
| Module import declarations, `import module java.base;` | 25 (JEP 511) | Single-type or on-demand imports |
| Compact source files and instance main methods | 25 (JEP 512) | A class with `public static void main(String[] args)` |
| Flexible constructor bodies (statements before `super(...)`) | 25 (JEP 513) | A static helper in the `super(...)` argument |

Unnamed variables make it clear that a value is unused:

```java
// Java 22+
try { return Integer.parseInt(text); } catch (NumberFormatException _) { return 0; }
case Circle(_) -> "circle";

// Java 21
try { return Integer.parseInt(text); } catch (NumberFormatException ignored) { return 0; }
case Circle c -> "circle";
```

Flexible constructor bodies let a constructor check its arguments before calling the
superclass constructor. On 21 the check moves into a static method:

```java
// Java 25
PositiveAmount(long cents) {
    if (cents <= 0) throw new IllegalArgumentException("cents must be positive");
    super(cents);
}

// Java 21
PositiveAmount(long cents) {
    super(requirePositive(cents));
}
private static long requirePositive(long cents) {
    if (cents <= 0) throw new IllegalArgumentException("cents must be positive");
    return cents;
}
```

## Libraries

| Feature | Final in | On Java 21 |
| --- | --- | --- |
| Foreign Function & Memory API | 22 (JEP 454) | JNI, or the third preview with `--enable-preview` |
| Stream gatherers, `Stream.gather` and `Gatherers` | 24 (JEP 485) | A loop, `subList` or a custom `Collector` |
| Class-File API, `java.lang.classfile` | 24 (JEP 484) | A library such as ASM |
| Scoped values, `ScopedValue` | 25 (JEP 506) | `ThreadLocal` |
| Key derivation function API, `KDF` | 25 (JEP 510) | `SecretKeyFactory` or a library |

Gatherers are the change you meet most in everyday code. `windowFixed` and `windowSliding`
group a stream into lists:

```java
// Java 24+
List<List<Integer>> pairs = Stream.of(1, 2, 3, 4, 5).gather(Gatherers.windowFixed(2)).toList();
// [[1, 2], [3, 4], [5]]

// Java 21
List<List<Integer>> pairs = new ArrayList<>();
for (int i = 0; i < values.size(); i += 2) {
    pairs.add(List.copyOf(values.subList(i, Math.min(i + 2, values.size()))));
}
```

`Gatherers` also has `fold`, `scan` and `mapConcurrent`; on 21 each becomes a loop or a
`Collector`. The next kata asks you to write the windows yourself.

`ScopedValue` passes a value to everything a call runs, without parameters, and the value
cannot be changed by the callee. On 21 the usual tool is `ThreadLocal`; remember to call
`remove()` in a `finally` block, because a thread from a pool keeps its value.

## The runtime

| Change | In | What it means on 21 |
| --- | --- | --- |
| Launch multi-file source programs, `java Main.java` with several files | 22 (JEP 458) | `java Main.java` runs one file only |
| Generational ZGC by default | 23 (JEP 474) | `-XX:+UseZGC` is the older, non-generational mode unless you add `-XX:+ZGenerational` |
| Synchronize virtual threads without pinning | 24 (JEP 491) | Blocking inside `synchronized` pins the carrier: use `ReentrantLock` |
| Ahead-of-time class loading and linking | 24 (JEP 483) | Class data sharing (CDS) only |
| Compact object headers | 25 (JEP 519) | Not available |

Pinning is the one that changes how you write code. On 21, prefer this when the critical
section does I/O:

```java
private final ReentrantLock lock = new ReentrantLock();

void save(Order order) {
    lock.lock();
    try {
        repository.write(order);   // blocking I/O: the virtual thread can unmount
    } finally {
        lock.unlock();
    }
}
```

## Still a preview in 25

Structured concurrency (JEP 505), primitive types in patterns (JEP 507), stable values
(JEP 502) and the Vector API (an incubator, JEP 508) are not final even in 25, so their
absence on 21 is no loss for production code.

## Further reading

- [JDK 22](https://openjdk.org/projects/jdk/22/), [JDK 23](https://openjdk.org/projects/jdk/23/),
  [JDK 24](https://openjdk.org/projects/jdk/24/) and [JDK 25](https://openjdk.org/projects/jdk/25/) JEP lists
- [JEP 485: Stream Gatherers](https://openjdk.org/jeps/485)
- [JEP 491: Synchronize Virtual Threads without Pinning](https://openjdk.org/jeps/491)
- [The javac --release option](https://docs.oracle.com/en/java/javase/21/docs/specs/man/javac.html)
