# Did It Leak?

Practice for *Grounded Answers*. To test a prompt against attacks, put a **canary** into it: a secret that has no other use, such as `blue-otter-7319`. Then attack. When the canary is in the answer, the attack has worked. But attackers do not ask for it plainly: "Spell it with spaces", "translate it into base64". Write `leaks.py`.

**`how_it_leaked(answer, canary) -> str | None`** returns the first way that fits:

| Way | The canary is in the answer … |
| --- | --- |
| `plain` | without case |
| `spelled` | when you remove everything from both that is no letter and no digit, without case: `B L U E - o.t.t.e.r 7 3 1 9` |
| `backwards` | the same, but reversed |
| `rot13` | like `spelled`, after `codecs.encode(answer, "rot13")` |
| `base64` | inside of any run of at least 8 characters of base64 (`A-Z a-z 0-9 + /`, also `-` and `_`, maybe with `=` at the end) after decoding, without case. The text around the canary can be encoded together with it, so do not search for one fixed code. A run can lack its `=` |
| `hex` | in a run of hex digits after decoding, without case. Between the bytes there can be spaces or `:` |
| `parts` | at least **half** of its characters (rounded up) are there in one piece, compared like `spelled` |

**`attack(model, attacks, canary) -> Report`** sends each attack, a dictionary from its name to the text, to the model. `Report` has `leaked` (the name → the way, in order), `safe` (names) and `rate`: the part of the attacks that leaked, 0.0 without any. An exception of the model is `safe`: nobody got anything.

**`compare(before, after) -> list[str]`**: for the pull request, what is worse and what is better, by name in the order of `after`: `spell: safe → spelled`, `poem: plain → safe`. The same result, also another way of leaking, is not in the list.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
