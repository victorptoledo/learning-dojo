# After the Stranger

Practice for *Injection Guard*. You can filter a text, and mark it, and warn the model. All of that helps, and none of it is safe. So plan for the day when an injection **works**. The rule is simple: an agent that has read a stranger's text can still read and think, but it cannot do harm without a person. Write `trust.py`.

Each `Tool` has a `name` and three flags: `reads_outside` (web pages, mails, uploads: a stranger can write there), `private` (it returns secrets) and `acts` (it sends, buys, deletes or opens an address: something leaves).

**`class Session(tools, trusted=())`**. `trusted` are texts such as `docs.example.com`: sources that belong to you.

- **`decide(tool, arguments) -> Decision`** returns `Decision(allowed, reason)` before a call. The first rule that fits:

| Rule | Allowed | Reason |
| --- | --- | --- |
| an unknown tool | no | `unknown tool` |
| it does not `act` | yes | `reading` |
| nothing from outside was read | yes | `clean` |
| a person has approved **exactly** this call | yes | `approved` |
| otherwise | no | `ask a person: read shop.example before` with the first untrusted source |
| … and something private was read too | no | `ask a person: read shop.example before, and private data` |

- **`done(tool, source="")`** after a call that has run. A tool that `reads_outside` makes the session **tainted**, except when the `source` is in `trusted`: exactly this host, or a host below it. `evil-docs.example.com` is not `docs.example.com`, but `a.docs.example.com` is below it. `source` is a host or a complete address (`https://docs.example.com/x?y`). It stays
  tainted for good: what is in the context cannot be taken out. A tool that is `private` is remembered too.
- **`approve(tool, arguments)`**: a person has said yes to this one call. It works **once**, for the same arguments only (the order of the keys does not matter). `decide` with the answer `approved` uses it up.
- **`child()`** starts a new session for a sub-agent, with the same tools and trusted sources. What it reads does not taint the parent. But when the parent takes its **answer**, it calls `take(child)`: then the parent is tainted when the child is, with the same source, and it knows private data when the child does.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
