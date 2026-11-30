Rewrite `index.html` with semantic HTML. Keep every text of the starter, and make it a
complete document (`<!doctype html>`, `lang="en"`, a `<title>` with Ana's name, the viewport
`meta`, `style.css` and `app.js` linked).

| Part | Contract |
|---|---|
| `header` | the name as the page's only `h1`, the role, and the Print button |
| `main` | the sections **Experience** and **Education**, each with its `h2`, in that order; each of the three jobs is an `article` whose `h3` is the job title |
| `aside` | **Contact** and **Skills**, each with its `h2`; the contact is an `address` with a `mailto:` link, a `tel:` link in E.164 (`tel:+551155550100`) and a link to the profile; the skills are a `ul` with one `li` per skill |
| `footer` | the "Updated" line |
| dates | every date is a `<time datetime="...">`: `YYYY-MM` for months, `YYYY` for a year |
| Print | a `<button type="button" id="print">` named Print; `app.js` makes it call `window.print()` |

The tests also run html-validate and axe-core (WCAG 2.2 AA): both must be clean. Two rules catch most first tries: a phone number keeps its spaces as `&nbsp;` so it never wraps, and links stacked on top of each other need room to be tapped (one paragraph per link gives it).

> [!TIP]
> Put `main` before the `aside` in the HTML: that is the reading order on a phone and for a
> screen reader. Stage 2 moves the aside to the left on wide screens with CSS only.
