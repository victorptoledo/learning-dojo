Add `sections(document, budget) -> list[str]` and `map_reduce(model, document, question, budget,
workers=4) -> str`. Tokens are estimated as `ceil(len(text) / 4)`, as in the katas.

**Sections.** Paragraphs are separated by a blank line (a line with only spaces counts) and
stripped; empty ones are dropped. Go through them in order: a paragraph joins the current
section (with `"\n\n"` between) when the joined text stays within `budget` tokens; otherwise it
starts a new section. A paragraph over the budget on its own is kept whole in its own section.
A budget below 1 is a `ValueError`.

**Map.** Ask the model once per section, all of them through a `ThreadPoolExecutor` with
`workers` threads, with this system prompt:

```text
Take notes from one section of a document that help answer the question. If the section has nothing relevant, answer NONE.
```

and the user message `<section index="I">SECTION</section>` + `"\n"` +
`<question>QUESTION</question>` (`I` counts from 1; section and question escaped).

**Reduce.** Strip each note; drop the empty ones and `NONE` in any case. When nothing is left,
return `"not found"` without another call. Otherwise call the model once more with:

```text
Answer the question using only the notes, which are in document order.
```

and one `<note section="I">NOTE</note>` line per kept note, in section order (notes escaped:
they are model output, untrusted too), then the `<question>` line. Return its reply.

> [!TIP]
> `pool.map` returns results in the order of its inputs, whatever order they finish in.
