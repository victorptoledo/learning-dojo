Add the print styles to `style.css`. The screen layout of stage 2 must not change.

| Rule | Why |
|---|---|
| `@page { size: A4; margin: ...; }` | the paper, set by the page itself |
| the Print button is not printed (`display: none` in `@media print`) | paper has no buttons |
| black text on a white background, links black too | printers and photocopies |
| one column, with the aside (contact and skills) **before** main | the first thing a reader of the paper needs |
| web links print their address: `a[href^="http"]::after { content: " (" attr(href) ")"; }`; mail and phone links do not | paper has no hover |
| `break-inside: avoid` on each job, `break-after: avoid` on `h2` and `h3` | a heading at the bottom of a page, or half a job on the next, reads badly |

The tests switch the page to print media, check the computed styles and render it to a PDF,
which must be one or two A4 pages.

> [!TIP]
> In print, `grid-template-areas` can put the aside first without touching the HTML.
