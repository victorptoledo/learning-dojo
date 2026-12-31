# Ticket Label

Practice for *Hello, Dojo*. A theatre prints a label on each ticket. Write the two methods of
`TicketLabel` in `src/main/java/dojo/TicketLabel.java`.

| Method | Returns |
| --- | --- |
| `seat(int number)` | `"seat 007"`: the number with at least three digits |
| `label(String show, int number)` | `"HAMLET - seat 007"`: the show without spaces at both ends, in upper case, then `" - "` and the seat |

```text
label("Hamlet", 7)      ->  "HAMLET - seat 007"
label("  Cats ", 1204)  ->  "CATS - seat 1204"
label("   ", 7)         ->  "FREE SHOW - seat 007"   (blank: no show name)
label(null, 7)          ->  "FREE SHOW - seat 007"   (null counts as blank too)
```

Delete each `throw` line and write the body. Call `seat` from `label`, so the rule for the number is
in one place.

Tools: `"seat %03d".formatted(number)` pads with zeros, `text.strip()`, `text.isBlank()`,
`text.toUpperCase()`, `text == null` (check it **before** you call a method on `text`), and the
ternary `condition ? a : b`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
