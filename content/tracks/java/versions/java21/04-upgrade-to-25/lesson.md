# Moving Java 21 Code to Java 25

Java 25 (September 2025) is the long-term support release after 21. Moving between two
LTS releases is usually quiet for application code: almost all the changes are additions.
What breaks is around the code: build plugins, libraries that read bytecode, JVM flags and
the container image. This lesson is a plan in small steps, each one easy to undo. It relies
on the two previous lessons and on Build and Testing (Intermediate).

## Step 1: build and test on JDK 25, still as Java 21

Install JDK 25 next to 21 and run the build with it **without changing the release**:

```xml
<maven.compiler.release>21</maven.compiler.release>
```

The bytecode is still Java 21, so the service could still run on a Java 21 JVM, but the
compiler, the test run and every plugin now run on 25. Most upgrade problems show up here,
and none of them has touched production yet. With Gradle, set the toolchain
(`java { toolchain { languageVersion = JavaLanguageVersion.of(25) } }`) and the release
separately (`options.release = 21`).

## Step 2: update what reads bytecode

Java 25 class files have major version **69** (Java 21 was 65). Tools that read or write
bytecode refuse versions they do not know, usually with "Unsupported class file major
version 69". Update them before you blame the JDK:

- Build plugins: the compiler, Surefire, JaCoCo and any code generator.
- Annotation processors and compiler plugins, such as Lombok.
- Libraries that generate classes at run time: Byte Buddy (used by Mockito and Hibernate),
  ASM, cglib.
- Frameworks: use a release of Spring, Quarkus or Micronaut that lists Java 25 as
  supported.

## Step 3: check what was removed or now warns

| Release | Change | What to look for |
| --- | --- | --- |
| 21 | Warning when an agent is loaded into a running JVM (JEP 451) | Mockito's inline mocks: add it as `-javaagent` in Surefire |
| 23 | ZGC is generational by default (JEP 474) | `-XX:+ZGenerational` is no longer needed |
| 24 | Security Manager permanently disabled (JEP 486) | Code that calls `System.setSecurityManager`, which now throws `UnsupportedOperationException` |
| 24 | Non-generational ZGC removed (JEP 490) | `-XX:+ZGenerational` and `-XX:-ZGenerational` in start scripts: ignored with a warning |
| 24 | Warnings for `sun.misc.Unsafe` memory access (JEP 498) and for JNI (JEP 472) | Old serialization, buffer or native libraries |
| 24, 25 | Windows 32-bit x86 removed (JEP 479), then the 32-bit x86 port (JEP 503) | 32-bit build agents or images |
| 25 | The experimental Graal JIT compiler removed from Oracle's JDK | Start scripts that turned it on |

Two JDK tools find much of this for you:

```bash
jdeps --jdk-internals target/app.jar        # internal APIs your code or libraries use
jdeprscan --release 25 target/app.jar       # APIs deprecated or removed by 25
```

## Step 4: raise the release and switch the runtime

Set `<maven.compiler.release>25</maven.compiler.release>`, change the container base image
to a Java 25 JDK or JRE, and review the JVM flags in start scripts and manifests. Run the
service under load next to the 21 version and compare memory, startup and latency before
moving all traffic. Java 25 can also cut memory with compact object headers
(`-XX:+UseCompactObjectHeaders`, a product option since JEP 519); turn it on as a separate
change so you can measure it.

## Step 5: adopt the new features, one at a time

After the service runs on 25, start with changes that remove workarounds:

1. **Pinning:** `ReentrantLock` used only to avoid pinning virtual threads can go back to
   `synchronized` (JEP 491).
2. **Unused variables:** `_` in catch blocks, lambdas and patterns (JEP 456).
3. **Windows and running totals:** `Gatherers.windowFixed`, `windowSliding`, `fold` and
   `scan` instead of hand-written loops (JEP 485).
4. **Constructors:** validate before `super(...)` (JEP 513).
5. **Context:** `ScopedValue` for request data now kept in `ThreadLocal` (JEP 506).

Leave previews (structured concurrency, primitive types in patterns, stable values) for
later: they need `--enable-preview` and may change.

## Further reading

- [JDK 25 project page and JEP list](https://openjdk.org/projects/jdk/25/)
- [Oracle: Significant changes in JDK 25](https://docs.oracle.com/en/java/javase/25/migrate/significant-changes-jdk-25.html)
- [JEP 486: Permanently Disable the Security Manager](https://openjdk.org/jeps/486)
- [The jdeps tool](https://docs.oracle.com/en/java/javase/25/docs/specs/man/jdeps.html)
