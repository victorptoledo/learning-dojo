# Settings Without Java 11

A service still runs on **Java 8**: the kata's `pom.xml` sets `maven.compiler.release` to 8 and
the dojo compiles `src/main` with `--release 8`. So `var`, `List.of`, `Map.of`, `String.isBlank`,
`strip`, `lines` and `repeat`, `Optional.isEmpty`, `Predicate.not` and
`Collectors.toUnmodifiableList` are not available. (The tests use JUnit 6, which needs Java 17,
so they are compiled separately.) Implement `Settings`:

1. `parse(text)`: one setting per line, `key = value`, split at the **first** `=`; keys and
   values are trimmed. Lines may end in `\n` or `\r\n`. Blank lines and lines whose first
   non-blank character is `#` are skipped. A line without `=` or with an empty key throws
   `IllegalArgumentException` whose message contains `line N` (counting from 1). A key that
   repeats keeps the last value. The map keeps the order in which keys first appear and is
   unmodifiable.
2. `get(settings, key)`: the value as an `Optional<String>`, empty when the key is missing.
3. `intValue(settings, key, defaultValue)`: the value as an `int`, or `defaultValue` when the key
   is missing or the value is not a number.
4. `keysWithPrefix(settings, prefix)`: the keys that start with `prefix`, sorted, as an
   unmodifiable list.
5. `banner(title, width)`: `title` with a space on each side, centred in `=` signs to exactly
   `width` characters; when the `=` signs cannot be split evenly, the extra one goes on the
   right. `banner("db", 10)` is `"=== db ==="`. A width that leaves less than one `=` on each
   side throws `IllegalArgumentException`.
