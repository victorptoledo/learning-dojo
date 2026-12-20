Add a statistics panel, in `index.html` after the status:

```html
<button id="stats-toggle" type="button" aria-expanded="false" aria-controls="stats">Show statistics</button>
<div id="stats" hidden></div>
```

The button opens and closes the panel: `aria-expanded`, the `hidden` attribute and the text
(`Show statistics` / `Hide statistics`) change together.

Most visitors never open it, so its code lives in its own module, **`stats.js`**, which the
page does **not** download until the panel is first opened: load it with `import("./stats.js")`
then, and keep the module for the next time (one download in all). Bundlers turn the same
`import()` into a separate chunk: this is code splitting.

`stats.js` exports `renderStats(container, reviews)`, which replaces the container's content
with a table:

| | |
| --- | --- |
| caption | `Ratings` |
| header row | `Stars`, `Reviews`, `Share`, as `th scope="col"` |
| one row per rating, 5 down to 1 | `5 stars` (`1 star`) as `th scope="row"`, the count, the share as a rounded percentage (`25%`; `0%` with no reviews) |

If the module cannot load, the panel says `Statistics could not load.`
