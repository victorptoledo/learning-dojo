# Moving Java 8 Code to Java 11

Java 11 (September 2018) is the first long-term support release after 8, and moving to it is the
hardest Java upgrade: Java 9 introduced the module system, which hides the JDK's internals, and
Java 11 removed the Java EE modules that many applications used without knowing it. This lesson
is a plan in small steps, each easy to undo. It relies on the previous lessons of this folder and
on Build and Testing (Intermediate).

## Step 1: build and test on JDK 11, still as Java 8

Run the build on JDK 11 with `<maven.compiler.release>8</maven.compiler.release>`. Use recent
Maven plugins (compiler 3.8 or later, Surefire 2.22 or later) and update everything that reads
bytecode: Lombok, Mockito and Byte Buddy, ASM, Hibernate, Spring (5.1 or later supports 11).
Java 11 class files have major version **55**.

## Step 2: fix what Java 9 to 11 broke

| Release | Change | What to do |
| --- | --- | --- |
| 11 | Java EE and CORBA modules removed (JEP 320): JAXB, JAX-WS, `javax.activation`, `javax.annotation`, JTA | Add them as dependencies, for example `jakarta.xml.bind-api` with an implementation |
| 9 | JDK internals encapsulated: `sun.misc.BASE64Encoder` and other `sun.*` classes | `java.util.Base64`; `jdeps --jdk-internals app.jar` finds the rest. `sun.misc.Unsafe` stays reachable |
| 9 | Illegal reflective access to JDK internals prints a warning (an error from 16 on) | Update the library; add `--add-opens` only as a stopgap |
| 9 | Version string: `9`, `11.0.2`, no longer `1.8.0_202` | `Runtime.version().feature()` |
| 9 | The system class loader is no longer a `URLClassLoader` | Code that casts it to add jars at run time |
| 9 | `rt.jar`, `tools.jar`, the extension and endorsed directories are gone | Put the jars on the class path |
| 9 | CLDR locale data by default (JEP 252) | Dates and numbers may format differently per locale; `-Djava.locale.providers=COMPAT` restores the old data |
| 9 | Unified logging: `-XX:+PrintGCDetails` and `-Xloggc` only map to it with a warning; `-XX:+PrintGCDateStamps` and similar flags stop the JVM | `-Xlog:gc*:file=gc.log` |
| 9 | G1 is the default collector | Compare throughput and pause times; `-XX:+UseParallelGC` keeps the old one |
| 11 | Nashorn deprecated (removed in 15) | Plan a move to GraalJS |

`-XX:MaxPermSize` has done nothing since Java 8; current JDKs refuse to start with it.

## Step 3: raise the release and switch the runtime

Set the release to 11, move the container image to a Java 11 JDK or JRE, and run the tests and a
load test. Containers: Java 10 and later read the container's memory and CPU limits.

## Step 4: adopt the new features

1. `var` for local variables whose type is obvious.
2. `List.of`, `Set.of`, `Map.of` and `List.copyOf` for unmodifiable collections.
3. `isBlank`, `strip`, `lines`, `repeat`, `Files.readString` and `Optional.isEmpty`.
4. `java.net.http.HttpClient` instead of `HttpURLConnection`.

## Further reading

- [JDK 11 features](https://openjdk.org/projects/jdk/11/)
- [JEP 320: Remove the Java EE and CORBA Modules](https://openjdk.org/jeps/320)
- [Oracle JDK 11 Migration Guide](https://docs.oracle.com/en/java/javase/11/migrate/index.html)
