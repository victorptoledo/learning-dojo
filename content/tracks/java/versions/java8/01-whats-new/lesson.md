# What Java 8 Added: Lambdas, Streams and java.time

Java 8 (March 2014) was the release that brought functional programming to Java, and much of
the Java still running today was written for it. The phases of this track teach Java 25; this
lesson shows what Java 8 added over Java 7, so you can read Java 8 code and tell it from what
came before and after. It relies on the Fundamentals phase.

## Lambdas and method references

```java
// Java 7
Collections.sort(users, new Comparator<User>() {
    @Override
    public int compare(User a, User b) {
        return a.getName().compareTo(b.getName());
    }
});

// Java 8
users.sort(Comparator.comparing(User::getName));
```

A lambda implements a **functional interface**, an interface with one abstract method:
`Runnable`, `Comparator`, and the new `java.util.function` types `Function`, `Predicate`,
`Supplier`, `Consumer` and `BiFunction`. **Default and static methods** in interfaces let the
JDK add `forEach`, `removeIf`, `sort` and `Comparator.thenComparing` to existing interfaces.

## Streams and Optional

```java
Map<String, Long> byCity = users.stream()
    .filter(u -> u.getAge() >= 18)
    .collect(Collectors.groupingBy(User::getCity, Collectors.counting()));

Optional<User> admin = users.stream().filter(User::isAdmin).findFirst();
String name = admin.map(User::getName).orElse("nobody");
```

Java 8 collects with `Collectors.toList()`; the result is a mutable `ArrayList`, and there is no
`Stream.toList()` (16). `Optional` has `map`, `filter`, `flatMap`, `orElse`, `orElseGet`,
`orElseThrow(supplier)`, `ifPresent` and `isPresent`.

## More of the library

| Feature | What it does |
| --- | --- |
| `java.time` (JSR 310) | `LocalDate`, `LocalDateTime`, `ZonedDateTime`, `Instant`, `Duration` and `DateTimeFormatter`, immutable and thread-safe, replacing `Date`, `Calendar` and `SimpleDateFormat` |
| `Map` helpers | `getOrDefault`, `putIfAbsent`, `computeIfAbsent`, `merge`, `forEach` |
| `CompletableFuture` | Composable asynchronous results |
| `String.join`, `StringJoiner`, `java.util.Base64` | Text and encoding helpers |
| Nashorn | A JavaScript engine in the JDK (removed in 15) |

## The JVM

The permanent generation (PermGen) is gone; class metadata lives in native memory, the
**Metaspace**, so `-XX:MaxPermSize` no longer does anything. Java 8 class files have major
version **52**.

## Further reading

- [JDK 8 features](https://openjdk.org/projects/jdk8/features)
- [Lambda expressions (The Java Tutorials)](https://docs.oracle.com/javase/tutorial/java/javaOO/lambdaexpressions.html)
