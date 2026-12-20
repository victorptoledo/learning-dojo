Deleting by mistake is easy; make it reversible instead of asking "Are you sure?".

Add an empty live region after the table, inside the expenses section:

```html
<div id="undo" role="status"></div>
```

- Deleting an expense puts `Deleted <description>. ` and an `Undo` button in `#undo`, and
  moves the focus to that button (the row the focus was on is gone).
- **Undo** puts the expense back at the same position, with everything that depends on it
  (total, balances, transfers), empties `#undo`, and focuses the restored row's delete
  button.
- Only the last deletion can be undone: a new deletion replaces the offer.
- The offer disappears after **5 seconds** (each deletion gets its own 5 seconds). If the
  focus was on it, move the focus to the description field.
- Adding an expense withdraws the offer.

> [!TIP]
> Keep `{ expense, index }` of the last deletion and one timer id: `clearTimeout` before every
> new `setTimeout`. A `role="status"` region is announced politely by screen readers when its
> text changes, without stealing the focus on its own.
