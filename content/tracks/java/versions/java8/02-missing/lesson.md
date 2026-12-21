# What Java 8 Lacks Next to Java 11

Java 11 (September 2018) is the long-term support release after 8. A project that still builds
with `<maven.compiler.release>8</maven.compiler.release>` (`javac --release 8`) compiles against
the Java 8 language and API, even on a newer JDK: anything from Java 9, 10 or 11 is a compile
error. This lesson lists what is missing and the Java 8 way to write each. It relies on the
previous lesson and on Streams (Intermediate).

## Language

| Java 9 to 11 | Since | On Java 8 |
| --- | --- | --- |
| `var list = new ArrayList<String>();` | 10 | `List<String> list = new ArrayList<>();` |
| `(var x, var y) -> x + y` | 11 | `(x, y) -> x + y` |
| Private methods in interfaces | 9 | A static helper in another class |
| `try (resource)` on an existing effectively final variable | 9 | `try (Reader r = resource)` |
| `new Comparator<>() { ... }`, diamond with an anonymous class | 9 | Write the type arguments |

## Collections and streams

| Java 9 to 11 | Since | On Java 8 |
| --- | --- | --- |
| `List.of(a, b)`, `Set.of`, `Map.of`, `Map.entry` | 9 | `Collections.unmodifiableList(Arrays.asList(a, b))`, a `HashMap` wrapped with `unmodifiableMap` |
| `List.copyOf`, `Collectors.toUnmodifiableList()` | 10 | `Collectors.collectingAndThen(toList(), Collections::unmodifiableList)` |
| `takeWhile`, `dropWhile`, `Stream.ofNullable`, `iterate` with a condition | 9 | A loop |
| `Optional.isEmpty()` | 11 | `!optional.isPresent()` |
| `Optional.ifPresentOrElse`, `or`, `stream` | 9 | `if (optional.isPresent()) ... else ...` |
| `Predicate.not(String::isBlank)` | 11 | A lambda: `s -> !s.trim().isEmpty()` |

`List.of` and `Collections.unmodifiableList` differ: `List.of` rejects `null` elements and is a
copy, while `unmodifiableList` is a view of a list that may still change underneath.

## Strings and files

| Java 11 | On Java 8 |
| --- | --- |
| `s.isBlank()` | `s.trim().isEmpty()` (`trim` removes characters up to U+0020; `isBlank` and `strip` use `Character.isWhitespace`) |
| `s.strip()`, `stripLeading()`, `stripTrailing()` | `s.trim()` |
| `s.lines()` | `new BufferedReader(new StringReader(s)).lines()` |
| `s.repeat(n)` | A `StringBuilder` loop, or `String.join("", Collections.nCopies(n, s))` |
| `Files.readString(path)`, `Files.writeString(path, text)` | `new String(Files.readAllBytes(path), StandardCharsets.UTF_8)`, `Files.write(path, text.getBytes(UTF_8))` |
| `in.transferTo(out)` (9) | A buffer loop |

## Platform

- **`java.net.http.HttpClient`** (11): on 8, `HttpURLConnection` or a library such as OkHttp or
  Apache HttpClient.
- **Modules** (9, `module-info.java`), **JShell** (9) and running a source file directly,
  `java Hello.java` (11).
- G1 became the default collector in 9; Java 8 uses the parallel collector by default.

## Further reading

- [JDK 9 features](https://openjdk.org/projects/jdk9/)
- [JDK 10 features](https://openjdk.org/projects/jdk/10/)
- [JDK 11 features](https://openjdk.org/projects/jdk/11/)
