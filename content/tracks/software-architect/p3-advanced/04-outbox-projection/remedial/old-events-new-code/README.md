# Old Events, New Code

Practice for *Outbox and Projection*. When the events are the truth, you keep them forever. The code changes, but an event from 2024 stays as it was written. The trick: **upcasters**. Each one translates an event from one version to the next, when it is read. So the rest of the code knows only the newest version.

A `Raw` event has `type`, `version` and `data` (a `Map<String, String>`). Write two classes.

**`Upcasters`**

- `Upcasters add(String type, int from, Function<Map<String, String>, Map<String, String>> change)`: translates this type from the version `from` to `from + 1`. It returns itself. The same step twice: `IllegalArgumentException`.
- `Raw upcast(Raw event)`: goes step by step to the newest version. This is one more than the highest `from` of this type, or 1 for a type without upcasters. An event that is **newer** than that, or a missing step in between, is an `IllegalStateException`: better stop than guess.
- A `change` gets a copy that it can edit. The old event must stay as it is.

**`LibraryCard`**: `static Card replay(List<Raw> events, Upcasters upcasters)` builds the state from all events of one card. `Card(name, borrowed, feeCents, version)`; `borrowed` is a sorted set of titles, and `version` is the number of events. The newest versions of the events:

| Type | Data | What it does |
| --- | --- | --- |
| `CardOpened` | `firstName`, `lastName` | the name is both with a space |
| `BookBorrowed` | `title` | adds the title |
| `BookReturned` | `title`, `feeCents` | removes the title, adds the fee |

Any other type is ignored, but it counts for `version`.

**`LibraryCard.upcasters()`** returns the steps for the history of this library:

- `CardOpened` 1 → 2: there was only `name`. The last word becomes `lastName`, and everything before is `firstName`. A single word is the `lastName`, with an empty `firstName`. (Then the name in the card has no space in front.)
- `BookReturned` 1 → 2: there was no fee. It is `0`.
- `BookReturned` 2 → 3: the fee was in `fee`, in whole euros. It becomes `feeCents`, and `fee` goes away.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
