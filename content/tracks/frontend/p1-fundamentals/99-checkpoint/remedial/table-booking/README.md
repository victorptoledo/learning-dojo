# Book a Table

Practice for *Checkpoint 1*. Write the booking form of a restaurant: the fields inside the `<form>` of **`index.html`**, and
their layout in **`style.css`**. No JavaScript.

**The fields**, in this order. Each one is a `<div class="field">` with its `<label>` and its control:

| Label | Control |
| --- | --- |
| `Name` | text, `name="name"`, `autocomplete="name"`, required |
| `Phone` | `type="tel"`, `name="phone"`, `autocomplete="tel"`, required, with a hint |
| `Day` | `type="date"`, `name="day"`, required |
| `Guests` | a `<select name="guests">` with the options `2`, `4` and `6` |

The hint of the phone is `<p id="phone-hint" class="hint">We only call if something changes.</p>`, inside the same `.field`. Tie it to the
input with `aria-describedby`, so that it is announced with the field. After the fields comes a `<button type="submit">Book</button>`.

**The layout**:

- by default a field is a column: the label above its control, and both start at the same left edge;
- from `40rem` a field is a grid with two columns, `8rem` and the rest: the label on the left and the control on the right, on the same
  row. The hint is under the control, in the second column;
- controls and the button are at least `44px` high, big enough for a thumb;
- `.field` and `.hint` are the only classes you need.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
