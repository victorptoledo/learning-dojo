# House Rules

Practice for *Your First Fitness Function*. That rule looked at who uses whom. A team also has rules about **names and places**, and in every review somebody must say them again. Write a small tool for such rules. A `Type` is a class with its package:

```java
record Type(String pkg, String name, Kind kind, Set<String> annotations) {}   // Kind: CLASS, INTERFACE, RECORD, ENUM
```

A rule has two halves: **which** types, and what they **must** be. In `Rules`:

| Which | Fits when |
| --- | --- |
| `all()` | always |
| `inPackage(String pkg)` | the type is in this package or below it. `shop.domain` has nothing to do with `shop.domainevents` |
| `named(String pattern)` | the name fits. `*` stands for any text, also an empty one, and everything else is meant literally: `*Repository`, `I*` |
| `ofKind(Kind kind)` | it is of this kind |
| `with(String annotation)` | it has this annotation |

All five return a `java.util.function.Predicate<Type>`, so that `and`, `or` and `negate` work already.

`Rule.of(String text, Predicate<Type> which, Predicate<Type> must)` makes a rule, and `rule.check(List<Type> types)` returns the violations, sorted, one text for each type:

```text
shop.domain.OrderDto: no DTOs in the domain
```

When `which` fits **no type at all**, the rule returns one line instead: `rule without types: no DTOs in the domain`. Somebody has renamed the package, and a rule that checks nothing is always green.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
