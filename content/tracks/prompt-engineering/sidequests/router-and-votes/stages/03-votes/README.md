Add `vote(model, system, user, samples=5, needed=3) -> Vote(answer, votes, samples)`, with
`Vote` a frozen dataclass of those three fields.

Sample the model with the same prompt, one call at a time, at most `samples` times:

- A reply's answer is the text of its **first** `<answer>...</answer>` tag (it may span lines),
  normalised: whitespace runs collapsed to one space, stripped, `casefold()`ed. No tag, or an
  empty answer, is an abstention.
- As soon as one answer has `needed` votes, return `Vote(answer, needed, calls made)`.
- As soon as no answer can reach `needed` any more (the best count so far plus the samples left
  is below `needed`), stop and return `Vote(None, best count, calls made)`.
- After all the samples without a winner, `Vote(None, best count, samples)`.

`needed` must be between 1 and `samples`, or it is a `ValueError` before any call.

> [!TIP]
> Stopping early is the point: on easy questions most votes end after `needed` calls, and on
> hopeless ones you do not pay for samples that cannot change the result.
