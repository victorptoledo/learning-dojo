# What Java 11 Added over 8

Java 11 (September 2018) is the long-term support release after 8, and the first after Java moved
to a release every six months: it gathers what Java 9 (2017), 10 (March 2018) and 11 added. The
phases of this track teach Java 25; this lesson shows what Java 11 code can use that Java 8 code
cannot. It relies on the Fundamentals phase.

## Language

- **`var`** (10): `var counts = new HashMap<String, Integer>();` infers the type of a local
  variable. Java 11 also allows it in lambda parameters, `(var x, var y) -> ...`, so they can
  carry annotations.
- **Private interface methods** (9), `try`-with-resources on an effectively final variable (9),
  and the diamond with anonymous classes (9).

## Library

| Feature | Since | Example |
| --- | --- | --- |
| Collection factories | 9 | `List.of(1, 2)`, `Set.of("a")`, `Map.of("k", 1)`, `Map.entry` |
| Unmodifiable copies | 10 | `List.copyOf(list)`, `Collectors.toUnmodifiableList()` |
| Stream additions | 9 | `takeWhile`, `dropWhile`, `Stream.ofNullable`, `iterate(seed, hasNext, next)` |
| Optional additions | 9, 10, 11 | `ifPresentOrElse`, `or`, `stream` (9), `orElseThrow()` (10), `isEmpty()` (11) |
| String methods | 11 | `isBlank`, `strip`, `lines`, `repeat` |
| Files | 11 | `Files.readString(path)`, `Files.writeString(path, text)` |
| `Predicate.not` | 11 | `lines.filter(Predicate.not(String::isBlank))` |
| HTTP client | 11 | `java.net.http.HttpClient`, with HTTP/2 and asynchronous calls |
| Process API | 9 | `ProcessHandle.current().pid()` |

```java
var client = HttpClient.newHttpClient();
var request = HttpRequest.newBuilder(URI.create("https://example.com/api")).build();
HttpResponse<String> response = client.send(request, HttpResponse.BodyHandlers.ofString());
```

## Platform

- **The module system** (9): the JDK is split into modules, and code outside the JDK can no
  longer compile against its internals (`sun.*`). Applications may stay on the class path.
- **JShell** (9), a REPL, and **single-file programs** (11): `java Hello.java` compiles and runs.
- **G1** is the default collector (9); **Flight Recorder** is open source (11); ZGC is
  experimental (11); TLS 1.3 (11).
- The **Java EE and CORBA modules** (JAXB, JAX-WS, `javax.activation`, `javax.annotation`) are
  removed (11), and Nashorn is deprecated.

Java 11 class files have major version **55**.

## Further reading

- [JDK 11 features](https://openjdk.org/projects/jdk/11/)
- [JDK 10 features](https://openjdk.org/projects/jdk/10/)
- [JDK 9 features](https://openjdk.org/projects/jdk9/)
