Before tuning, the data. Each example is `{"messages": [...]}` in chat format, as tuning APIs and
libraries expect, and may carry other keys (such as the customer) that you ignore here.

| Name | Does |
| --- | --- |
| `count_tokens(text)` | given: about four characters a token |
| `check_example(example)` | a list of problems, empty when the example is good (rules below) |
| `normalize(text)` | lower case, only the word characters, words joined by one space |
| `dedupe(examples)` | `(kept, dropped)`: an example whose user and assistant texts, normalized, repeat an earlier one is dropped (the system prompt does not count) |
| `split(examples, group_key, eval_share=0.1)` | `(train, eval)`: every example of one group goes to the same side, eval when the first 8 hex digits of the SHA-256 of `str(group_key(example))`, as a number, modulo 1000, are below `eval_share × 1000`; an `eval_share` outside `[0, 1)` is a `ValueError` |
| `prepare(examples, group_key, eval_share=0.1)` | checks, dedupes the valid ones and splits them, and returns a dict: `received`, `invalid` (index of each invalid example to its problems), `duplicates`, `train`, `eval` and `train_tokens` |

**Rules**, with the messages numbered from 1, and checked in this order:

| Rule | Problem |
| --- | --- |
| a non-empty list of messages | `no messages` |
| roles are `system`, `user` or `assistant`; an unknown one is skipped | `message 1: unknown role 'bot'` |
| content is text that is not blank | `message 1: empty content` |
| a system message only first | `message 2: system must come first` |
| then user and assistant alternate, starting with user | `message 2: expected user, got assistant` |
| only when there is no problem so far: the assistant has the last word | `the last message must be the assistant's` |
| only when there is no problem so far: at most `MAX_TOKENS` in all | `too long: 4101 tokens > 4096` |

> [!NOTE]
> A split by example leaks: two turns of the same conversation, one in train and one in eval,
> and the eval score measures memory. Split by whatever ties examples together.
