# What Java 25 Added over 21

Java 25 (September 2025) is the release this track teaches, and the long-term support release
after 21. The phases already use its features where they fit; this lesson gathers what changed
since 21 in one place and points to the lesson that teaches each one. Read it when you know
Java 21 and want the short list of differences.

## Language

| Feature | Final in | Taught in |
| --- | --- | --- |
| Unnamed variables and patterns, `_` (JEP 456) | 22 | Fundamentals: modern syntax, sealed types and patterns |
| Markdown documentation comments, `///` (JEP 467) | 23 | Not in the track |
| Module import declarations, `import module java.base;` (JEP 511) | 25 | Intermediate: build and testing |
| Compact source files and instance main methods (JEP 512) | 25 | First Steps: setup |
| Flexible constructor bodies (JEP 513) | 25 | Not in the track |

A compact source file is a file with methods and no class around them; `void main()` is enough
to run it, and the `IO` class (`IO.println`, `IO.readln`) is in `java.lang`. A flexible
constructor body may run statements, such as argument checks, before `super(...)` or
`this(...)`, as long as they do not use the object under construction.

## Libraries

| Feature | Final in | Taught in |
| --- | --- | --- |
| Foreign Function & Memory API (JEP 454) | 22 | Not in the track |
| Stream gatherers, `Stream.gather` and `Gatherers` (JEP 485) | 24 | Intermediate: streams |
| Class-File API (JEP 484) | 24 | Not in the track |
| Scoped values, `ScopedValue` (JEP 506) | 25 | Advanced: virtual threads and concurrency tools |
| Key derivation function API, `KDF` (JEP 510) | 25 | Not in the track |

## Runtime

| Change | In | Taught in |
| --- | --- | --- |
| Launch multi-file source programs (JEP 458) | 22 | Not in the track |
| Generational ZGC by default (JEP 474), the old mode removed (JEP 490) | 23, 24 | Mastery: the JVM under load |
| Synchronize virtual threads without pinning (JEP 491) | 24 | Advanced: virtual threads |
| Ahead-of-time class loading and linking (JEP 483), with easier flags and method profiling (JEPs 514, 515) | 24, 25 | Mastery |
| Compact object headers as a product option (JEP 519) | 25 | Mastery: the JVM under load |
| Security Manager permanently disabled (JEP 486) | 24 | Not in the track |
| 32-bit x86 removed (JEPs 479, 503) | 24, 25 | Not in the track |

Pinning is the change that most alters advice written for 21: on 25 a virtual thread that
blocks inside `synchronized` unmounts like anywhere else, so `ReentrantLock` is no longer needed
just to avoid pinning.

## Still previews or incubators in 25

| JEP | Feature |
| --- | --- |
| 505 | Structured concurrency (fifth preview) |
| 507 | Primitive types in patterns, `instanceof` and `switch` (third preview) |
| 502 | Stable values |
| 470 | PEM encodings of cryptographic objects |
| 508 | Vector API (tenth incubator) |

They need `--enable-preview` (or the incubator module) and may change, so keep them out of
production code. The Advanced phase shows structured concurrency as a preview.

## Further reading

- [JDK 25 project page and JEP list](https://openjdk.org/projects/jdk/25/), and those of
  [22](https://openjdk.org/projects/jdk/22/), [23](https://openjdk.org/projects/jdk/23/) and
  [24](https://openjdk.org/projects/jdk/24/)
- [Oracle: Significant changes in JDK 25](https://docs.oracle.com/en/java/javase/25/migrate/significant-changes-jdk-25.html)
- [JEP 512: Compact Source Files and Instance Main Methods](https://openjdk.org/jeps/512)
