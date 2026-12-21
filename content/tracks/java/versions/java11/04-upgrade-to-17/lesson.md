# Moving Java 11 Code to Java 17

Java 17 (September 2021) is the long-term support release after 11. The language only gained
features, but the JDK locked down its internals and removed several old components, so the
breaks come from libraries and JVM flags, not from your own code. This lesson is a plan in small
steps, each easy to undo. It relies on the previous lessons of this folder and on Build and
Testing (Intermediate).

## Step 1: build and test on JDK 17, still as Java 11

Run the build on JDK 17 with `<maven.compiler.release>11</maven.compiler.release>`. Java 17 class
files have major version **61**, so update everything that reads or writes bytecode: Lombok
(1.18.22 or later), Mockito and Byte Buddy, ASM, Hibernate, Jacoco, and Spring Boot (2.5 or
later supports 17).

## Step 2: fix what Java 12 to 17 changed

| Release | Change | What to do |
| --- | --- | --- |
| 16, 17 | JDK internals strongly encapsulated (JEP 396, 403); `--illegal-access` no longer works | Every "illegal reflective access" warning on 11 is now an `InaccessibleObjectException`: update the library, or add a narrow `--add-opens java.base/java.lang=ALL-UNNAMED` |
| 15 | Nashorn JavaScript engine removed (JEP 372) | `ScriptEngineManager().getEngineByName("nashorn")` returns `null`: add GraalJS or rewrite the scripts |
| 14 | CMS collector removed (JEP 363) | `-XX:+UseConcMarkSweepGC` is ignored with a warning: choose G1 (the default) or ZGC |
| 14 | Pack200 removed (JEP 367) | Old deployment tools |
| 15 | Biased locking disabled (JEP 374) | Code with heavy uncontended `synchronized` may be slower: measure |
| 16 | Warnings for synchronizing on value-based classes (JEP 390) | `synchronized (Integer)`, `new Integer(...)`: use a private lock object, `Integer.valueOf` |
| 17 | RMI activation removed (JEP 407); Security Manager and Applet API deprecated for removal | Plan replacements |

`jdeps --jdk-internals app.jar` lists internal APIs, and `jdeprscan --release 17 app.jar` lists
deprecated ones.

## Step 3: raise the release and switch the runtime

Set the release to 17, move the container image to a Java 17 JDK or JRE, and compare memory and
latency under load. ZGC is production-ready from 15 (`-XX:+UseZGC`).

## Step 4: adopt the new features

1. **Records** for DTOs and value classes, keeping accessor names in mind (`cents()`, not
   `getCents()`) where frameworks expect getters.
2. **Switch expressions** for enum mappings: the compiler checks every constant is covered.
3. **Text blocks** for SQL, JSON and templates.
4. **`instanceof` patterns**, **sealed classes** and `Stream.toList()`.

## Further reading

- [JDK 17 features](https://openjdk.org/projects/jdk/17/)
- [JEP 403: Strongly Encapsulate JDK Internals](https://openjdk.org/jeps/403)
- [Oracle JDK 17 Migration Guide](https://docs.oracle.com/en/java/javase/17/migrate/index.html)
