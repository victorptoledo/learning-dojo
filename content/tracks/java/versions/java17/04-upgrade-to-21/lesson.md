# Moving Java 17 Code to Java 21

Java 21 (September 2023) is the long-term support release after 17. As between any two LTS
releases, the code itself rarely breaks; what changes is around it, and one default (the
charset) changes how text is read. This lesson is a plan in small steps, each easy to undo. It
relies on the previous lessons of this folder and on Build and Testing (Intermediate).

## Step 1: build and test on JDK 21, still as Java 17

Run the build on JDK 21 with `<maven.compiler.release>17</maven.compiler.release>`. The bytecode
stays Java 17, but the compiler, the tests and every plugin run on 21. With Gradle, set the
toolchain to 21 and `options.release = 17`.

## Step 2: update what reads bytecode

Java 21 class files have major version **65** (Java 17 was 61). Update the build plugins,
Lombok and other annotation processors, and the libraries that generate classes at run time
(Byte Buddy for Mockito and Hibernate, ASM), and use a framework release that supports 21.

## Step 3: check what changed between 17 and 21

| Release | Change | What to look for |
| --- | --- | --- |
| 18 | **UTF-8 by default** (JEP 400) | `FileReader`, `FileWriter`, `Scanner`, `new String(bytes)` without a charset now use UTF-8 everywhere, also on Windows |
| 18 | Finalization deprecated for removal (JEP 421) | `finalize()` methods: move to `try`-with-resources or `Cleaner` |
| 18 | Core reflection reimplemented with method handles (JEP 416) | Frameworks that time or patch reflection |
| 20 | `Thread.stop` throws `UnsupportedOperationException` | Old code that kills threads |
| 20 | `java.net.URL` constructors deprecated | `new URL(text)`: use `URI.create(text).toURL()` |
| 21 | Warning when an agent is loaded into a running JVM (JEP 451) | Mockito's inline mocks: add it as `-javaagent` in Surefire |
| 21 | Windows 32-bit x86 deprecated for removal (JEP 449) | 32-bit build agents |

The charset change is the one that bites in production. A service on Windows that read
uploads in the platform charset (often windows-1252) now reads them as UTF-8, and accented
letters come out wrong. Name the charset wherever input is not UTF-8:

```java
Files.readString(path, Charset.forName("windows-1252"));
new InputStreamReader(in, StandardCharsets.UTF_8);
```

To find the reads that relied on the default, run the tests with `-Dfile.encoding=COMPAT`
(the old behaviour) and without it, and compare.

`jdeps --jdk-internals` and `jdeprscan --release 21` list internal and deprecated APIs in your
jars.

## Step 4: raise the release and switch the runtime

Set the release to 21, move the container image to a Java 21 JDK or JRE, and review the JVM
flags. Generational ZGC is available with `-XX:+UseZGC -XX:+ZGenerational` (not yet the
default in 21). Compare memory and latency under load before moving all traffic.

## Step 5: adopt the new features

1. **Virtual threads** for blocking work: `Executors.newVirtualThreadPerTaskExecutor()`
   instead of a large fixed pool. Do not pool them; limit the scarce resource (database
   connections, a `Semaphore`). On 21, a virtual thread that blocks inside `synchronized`
   stays pinned to its carrier, so use `ReentrantLock` around blocking I/O. Spring Boot 3.2 and
   later switch to them with `spring.threads.virtual.enabled=true`.
2. **Switch and record patterns** to replace `instanceof` chains over sealed types, so the
   compiler checks that every type is handled.
3. **Sequenced collections:** `getFirst`, `getLast` and `reversed` instead of index arithmetic.

## Further reading

- [JDK 21 project page and JEP list](https://openjdk.org/projects/jdk/21/)
- [JEP 400: UTF-8 by Default](https://openjdk.org/jeps/400)
- [JEP 444: Virtual Threads](https://openjdk.org/jeps/444)
- [Oracle: Significant changes in JDK 21](https://docs.oracle.com/en/java/javase/21/migrate/significant-changes-jdk-release.html)
