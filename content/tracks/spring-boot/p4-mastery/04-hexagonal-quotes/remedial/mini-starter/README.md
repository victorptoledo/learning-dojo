# A Starter of Your Own

Practice for *Hexagonal Quotes*. You add `spring-boot-starter-…` to a project and beans appear. There is no magic: a class with conditions, and one text file with its name. Build it for the library `stamp`, which gives every
document an id such as `INV-000001`. The package is `stamp`, **outside** `dojo`: the component scan of the application does not see it, exactly as with a real library.

`Stamper` (the interface) and `CountingStamper(prefix)` are done.

1. **`StampProperties`**: a record bound to `stamp.*` with a `prefix`, `DOC` by default (`@DefaultValue("DOC")`).
2. **`StampAutoConfiguration`**, an `@AutoConfiguration` that enables the properties and has one `@Bean`, a `CountingStamper` with the prefix:
   - not when the property `stamp.enabled` is `false`. Without the property, the bean is there (`matchIfMissing`);
   - not when the application has a `Stamper` of its own: `@ConditionalOnMissingBean`. The person who uses your library always wins.
3. **`src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports`**: one line, the full name of the class. This is how Spring Boot finds it.

Do not use `@Component` or `@Import` anywhere.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
