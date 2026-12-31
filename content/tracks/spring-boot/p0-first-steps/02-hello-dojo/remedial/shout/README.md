# Shout It

Practice for *Hello, Dojo*. Write one method in `ShoutController`:

```text
GET /shout/hey            ->  200  "HEY!"
GET /shout/hey?times=3    ->  200  "HEY! HEY! HEY!"
GET /shout/hey?times=0    ->  200  ""
GET /shout/hey?times=lots ->  400
```

- The word comes from the **path**: `@GetMapping("/shout/{word}")` and `@PathVariable`.
- The number comes from the **query**: `@RequestParam(defaultValue = "1") int times`. A missing number is `1`.
- The answer is the word in capital letters with a `!`, repeated and separated by one space.

You do not have to write the last line: Spring cannot turn `lots` into an `int`, so it answers `400` before your method runs. Use
`toUpperCase(Locale.ROOT)`, so that the answer does not depend on the language of the server.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
