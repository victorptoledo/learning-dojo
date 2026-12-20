# Settings Without Java 11

An old service still runs on Java 8 and reads its configuration from a small `key = value` file.
Write the parser and its helpers with the Java 8 API: no `var`, no `List.of`, no `isBlank`,
`lines` or `repeat` on strings, no `Collectors.toUnmodifiableList`. The kata is compiled with
`--release 8`, so those names do not compile. Press **Enter** to create the kata folder and open
it.
