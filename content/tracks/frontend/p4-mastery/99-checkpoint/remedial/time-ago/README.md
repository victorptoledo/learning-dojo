# Five Minutes Ago

Practice for the *Final Exam*. Write the custom element `<time-ago>` in **`time-ago.js`**. The server sends

```html
<time-ago datetime="2030-05-01T11:55:00Z">1 May 2030, 11:55</time-ago>
```

Without JavaScript the reader sees the date. With it, the text is `5 minutes ago`.

**`relative(ms, locale)`** turns a difference in milliseconds (`then - now`, so the past is negative) into words with
`new Intl.RelativeTimeFormat(locale, { numeric: "auto" })`. Use the biggest unit that fits at least once, and cut the rest (`Math.trunc`):

| Size | Unit |
| --- | --- |
| less than 1 minute | `second`, always with the value `0`: `now` |
| less than 1 hour | `minute` |
| less than 1 day | `hour` |
| otherwise | `day` |

**The element** `TimeAgo` (exported, and defined as `time-ago`):

- shows `relative(...)` in the language of `<html lang>`, and puts the original text in its `title`, so that the exact date is not lost;
- refreshes every 60 seconds **while it is in the page**: start the timer in `connectedCallback()` and stop it in `disconnectedCallback()`. The element can be moved, so this can happen
  many times;
- changes at once when the attribute `datetime` changes (`observedAttributes`);
- with a missing or invalid date, leaves the text from the server alone.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
