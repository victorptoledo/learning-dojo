Nested constructors read inside out. Write `DocumentBuilder`, which writes a document in reading
order:

```java
Document guide = DocumentBuilder.titled("User guide")
        .paragraph("Welcome to the dojo.")
        .section("Install")
            .paragraph("Download the release for your system.")
        .end()
        .build();
```

| Method | Does |
|---|---|
| `titled(title)` (static) | a new builder; a blank title fails at once, like `Document` |
| `section(title)` | opens a section inside the innermost open one (or the document) |
| `end()` | closes the innermost open section; with none open, `IllegalStateException` `no open section` |
| `paragraph(text)`, `image(src, alt)`, `code(language, code)` | add a leaf to the innermost open section, or to the document |
| `build()` | the `Document`; with a section still open, `IllegalStateException` `open section: TITLE` naming the innermost one |

Every method but `build` returns the builder. Content is checked where it is written, by the
records' own rules (an `IllegalArgumentException` that adds nothing). After `build()` the
builder is spent: every call is an `IllegalStateException` `already built`.

> [!TIP]
> A stack of open sections, each with its own list of children, turns `end()` into "pop, make a
> `Section`, add it to the new top".
