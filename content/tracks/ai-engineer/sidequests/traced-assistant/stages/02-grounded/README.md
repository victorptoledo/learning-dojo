Add grounded answers. A **model** is a function `model(prompt) -> str`; a **retriever** is
`retriever(question) -> [(chunk_id, text), ...]`.

| Name | Does |
| --- | --- |
| `REFUSAL` | `"I could not find a reliable answer."` |
| `Answer(text, citations, status)` | a dataclass |
| `build_prompt(question, chunks)` | the instructions (answer only from the sources, reply with JSON `{"answer": ..., "citations": [...]}`), then `Sources:` with one `[id] text` line per chunk, and ending with `Question: <question>` |
| `check_reply(reply, known_ids)` | `(answer stripped, citations, None)` when valid, else `(None, None, problem)` |
| `Grounded(model, retriever)` | with `.answer(question)` and `.calls`, the `(prompt, reply)` pairs of the last answer |

`check_reply` problems, checked in this order: `not valid JSON` (also for JSON that is not an
object), `missing answer` (absent, not a string or blank), `citations must be a non-empty list`
(of strings), `unknown citation: <id>` (the first id that was not retrieved).

`answer(question)`:

1. Redact the question (stage 1); retrieve with the original question (retrieval is yours,
   the model is a third party). No chunks: `Answer(REFUSAL, [], "refused")` without calling
   the model.
2. Call the model with `build_prompt(redacted question, chunks)`. Valid: `status "ok"`.
3. Invalid: call once more with the same prompt followed by a blank line and
   `Your previous reply was invalid: <problem>. Reply with JSON only.` Valid now:
   `"repaired"`; still invalid: the refusal.
4. Restore the PII in the answer text.
