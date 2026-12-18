The HTML is given: a form (`novalidate`, so the browser leaves the messages to you), an empty
table body `#expenses` and a total `#total`. Write `app.js`.

On submit, check every field with the **constraint validation API** (`field.validity`) and
show each problem in the field's error element (`#description-error`, `#amount-error`,
`#split-error`):

| Field | Problem | Message |
| --- | --- | --- |
| Description | empty, or only spaces | `Enter a description.` |
| Description | over 60 characters | `Use at most 60 characters.` |
| Amount | empty | `Enter an amount.` |
| Amount | below 0.01 | `The amount must be at least €0.01.` |
| Amount | more than two decimals | `Use at most two decimals.` |
| Split between | nobody checked | `Choose at least one person.` |

A field with a problem gets `aria-invalid="true"` and `aria-describedby` pointing at its
error element, so a screen reader reads the message with the field; a field without one has
no `aria-invalid` and an empty message. Focus the **first** field with a problem (the first
checkbox for the split).

When everything is valid, add a row to `#expenses`: description (trimmed), paid by, the
people sharing it in the order Ana, Bruno, Carla joined with `, `, the amount as `€45.00`
(`Intl.NumberFormat("en-IE", { style: "currency", currency: "EUR" })`), and an empty fifth
cell. Update `#total`, reset the form and focus the description again.

> [!TIP]
> Keep amounts as whole **cents** (`Math.round(Number(value) * 100)`): `0.1 + 0.2` is not
> `0.3` in floating point, and the next stage splits cents between people. Build cells with
> `textContent`, never by concatenating HTML: a description is user input.
