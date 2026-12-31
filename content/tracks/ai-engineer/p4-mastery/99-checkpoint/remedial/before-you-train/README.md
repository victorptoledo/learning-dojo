# Before You Train

Practice for the *Final Exam*. Fine-tuning takes hours and money, and a bad file gives a bad model. Most mistakes in such files are boring, so a program can find them. A file is JSONL: one line for each example, `{"messages": [{"role": "user", "content": "…"}, {"role": "assistant", "content": "…"}]}`. Write `dataset.py`.

**`read(text) -> tuple[list[Example], list[str]]`** returns the good examples as `Example(line, messages)` and the problems. Lines count from 1. Empty lines are skipped. For each bad line there is **one** text, the first that fits:

| Text | When |
| --- | --- |
| `line 3: no JSON` | it cannot be read |
| `line 3: no messages` | no object with a list `messages` that has at least one element, or a message is not an object with the texts `role` and `content` |
| `line 3: unknown role: bot` | a role that is not `system`, `user` or `assistant` |
| `line 3: roles out of order` | a `system` message is allowed only as the first one. After that, `user` and `assistant` take turns, beginning with `user` |
| `line 3: must end with assistant` | this is what the model learns |
| `line 3: empty answer` | an `assistant` message with only spaces |

**`duplicates(examples) -> list[tuple[int, int]]`**: pairs of lines `(first, later)` with the same messages. Compare without case and with any spaces as one. `first` is always the first line of its group.

**`leaks(train, test) -> list[int]`**: the lines of `test` whose **last question** (the last `user` message) is also a question somewhere in `train`, in any `user` message. Compare in the same way, and ignore everything that is no letter and no digit too. With leaks, the exam only shows who learned by heart.

**`split(examples, part, seed) -> tuple[list[Example], list[Example]]`** divides into train and test. `part` is the part for the test, such as `0.1`, and the number is `round(len(examples) * part)`. Examples with the same first question (compared as in `leaks`) must stay **together**: add shuffled groups to the test as long as they fit into the number. Both lists are in the order of the lines. The same seed gives the same split.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
