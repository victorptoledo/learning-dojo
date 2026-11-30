Write two more interpreters of the tree, each in its own class with a static method.

**`Markdown.render(Document) -> String`**: blocks separated by one blank line, and a final
newline.

| Node | Block |
|---|---|
| the document | `# TITLE` |
| a section | `## TITLE` for a section of the document, one more `#` per level below, at most six |
| a paragraph | its text |
| an image | `![ALT](SRC)` |
| code | a fence line with the language (` ```java `, or just ` ``` `), the code without its trailing whitespace, a closing ` ``` ` |

**`Toc.of(Document) -> List<String>`**: one line per section, in document order: two spaces per
level of nesting, the number, a space, the title. Sections are numbered by their position among
the sections of their parent (paragraphs and images between them take no number); a nested
section's number is its parent's, a dot and its own:

```text
1 Install
  1.1 Windows
  1.2 Linux
2 Use
```

> [!TIP]
> Passing the heading level (or the number prefix) down the recursion is all the state an
> interpreter needs.
