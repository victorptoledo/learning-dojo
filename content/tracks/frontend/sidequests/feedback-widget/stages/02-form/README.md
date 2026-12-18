Make `<star-rating>` a real form control. `index.html` now has `required` on it and a
**Start over** reset button.

- `static formAssociated = true` and `this.attachInternals()`: the element joins
  `form.elements`, and the internals give it a form value and validity.
- **Value:** `internals.setFormValue("4")` after every change; `null` while nothing is chosen,
  so an unrated, optional element sends no `score`.
- **Validity:** with `required` and no value, `setValidity({ valueMissing: true },
  "Choose a rating.", firstStar)` (the anchor is where the browser shows its bubble);
  otherwise `setValidity({})`. Re-check when `required` is added or removed.
- **API like a built-in:** `form`, `name` (the attribute), `validity`, `validationMessage`,
  `willValidate`, `checkValidity()`, `reportValidity()`, and a `required` property.
- **Reset:** `formResetCallback()` goes back to the value the element had when it was first
  connected.
- **Disabled:** `formDisabledCallback(disabled)` runs when the element or a `<fieldset>`
  around it is disabled: then clicks and keys change nothing, every star has `tabIndex = -1`
  and `aria-disabled="true"` (and loses it when enabled again). Disabled controls are never
  submitted; the browser handles that.

> [!NOTE]
> The browser blocks submitting an invalid form by itself: an invalid `<star-rating>` stops
> **Send feedback** exactly like an empty `<input required>`.
