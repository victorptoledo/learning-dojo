Write `Adr` and `AdrLog`.

**`Adr.parse(markdown)`** reads a record `Adr(number, title, date, status, supersedes)` from the
header: the first line is `# <number>. <title>`, then `Key: value` lines up to the first blank
line, with `Date` (ISO, required), `Status` (one of `STATUSES`: Proposed, Accepted, Rejected,
Deprecated, Superseded; required) and `Supersedes` (optional, numbers separated by commas). Any
other key, a malformed heading or a bad value is an `IllegalArgumentException`. Lines may end in
`\r\n`.

**`AdrLog.check(adrs, today, staleDays)`**: first, each number used twice (`ADR 2 is used
twice`). Then for each ADR by number, for each number it supersedes in order:

- `ADR 10 supersedes unknown ADR 12`;
- `ADR 4 is superseded by ADR 7 but says Accepted` (it should say Superseded);
- `ADR 10 supersedes ADR 11, which is newer`;

then about the ADR itself: `ADR 5 says Superseded but nothing supersedes it`, and `ADR 8 has
been proposed for 79 days` when that is more than `staleDays`.

**`AdrLog.index(adrs)`**: a Markdown table, `| # | Decision | Status |` and its separator row,
then one row per ADR by number; one that another supersedes shows `Superseded by <n>` (the
lowest such number).
