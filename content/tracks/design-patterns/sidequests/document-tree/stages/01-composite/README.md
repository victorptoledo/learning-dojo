Give the records of `Node` compact constructors, then write `Stats.of(node)`.

| Record | Rules (an `IllegalArgumentException` with the message when broken) |
|---|---|
| `Document(title, children)`, `Section(title, children)` | the title is stripped and not blank (`blank title`); `children` is not `null` and holds no `null` (`missing child`), holds no `Document` (`a document cannot be nested`), and is copied into an unmodifiable list |
| `Paragraph(text)` | stripped, not blank (`empty paragraph`) |
| `Image(src, alt)` | `src` not blank (`image without src`); `alt` stripped, `null` becomes `""` |
| `Code(language, code)` | `code` not `null` (`code without text`), kept as it is; `language` stripped, `null` becomes `""` |

**`Stats.of(node) -> Stats(words, images, sections, depth)`** for any node, over its whole
subtree:

| Field | Counts |
|---|---|
| `words` | words of the paragraphs (split on runs of whitespace); titles and code do not count |
| `images` | images |
| `sections` | sections, the node itself included when it is one |
| `depth` | the deepest nesting of sections: a document with sections inside sections has depth 2; a lone section has depth 1 |

Write it as a `switch` over `node` with one `case` per record and **no `default`**: when a sixth
record is added, the compiler then lists every operation that must handle it.

> [!TIP]
> A compact constructor (`public Section { ... }`) may reassign its parameters before the fields
> are set: `children = List.copyOf(children);`.
