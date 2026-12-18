Write `Release`.

| Method | Does |
| --- | --- |
| `requiredBump(changes)` | `MAJOR` when any change is breaking, else `MINOR` when any is an addition (a non-breaking kind ending in `-added`), else `PATCH` |
| `next(version, changes)` | the next version: `MAJOR` → `X+1.0.0`, `MINOR` → `X.Y+1.0`, `PATCH` → `X.Y.Z+1`; anything but three dot-separated numbers is an `IllegalArgumentException` |
| `changelog(version, changes)` | Markdown, see below |

**Changelog.** `## <version>`, then up to three sections in this order, each a blank line,
`### <title>` and one `- <where>: <kind>` line per change in the given order: `Breaking`,
`Added` (additions as above) and `Changed` (the rest). A section without changes is left out;
with no changes at all the changelog is the title, a blank line and `No changes to the
contract.`. Every line ends with a newline.
