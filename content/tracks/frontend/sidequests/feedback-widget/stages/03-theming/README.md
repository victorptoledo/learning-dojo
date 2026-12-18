Other teams must restyle the stars without forking the component, and without reaching
into its internals.

- **Custom properties** pass through the shadow boundary: `--star-color` (filled stars,
  default `#b35c00`), `--star-empty-color` (default `#767676`) and `--star-size` (the stars'
  `font-size`, default `1.5rem`).
- **Parts:** every star has `part="star"`; the stars up to the value have
  `part="star filled"`, so a page can write `star-rating::part(filled) { ... }`.
- **Custom states:** add `rated` to `internals.states` while a value is chosen and
  `disabled` while disabled, so a page can write `star-rating:state(rated)`.
- **Focus:** the focused star shows a `2px solid` outline (`:focus-visible`).
- **Forced colours** (Windows High Contrast): author colours are replaced by the system's,
  so in `@media (forced-colors: active)` give the filled stars the `Highlight` system colour,
  or they would look like the empty ones.

> [!TIP]
> Inside the shadow root, `:host` styles the element itself and `:host(:state(disabled))`
> matches it in a state. Read the custom properties with fallbacks:
> `color: var(--star-color, #b35c00)`.
