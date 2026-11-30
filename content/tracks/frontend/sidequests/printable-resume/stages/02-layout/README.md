Write `style.css`, mobile first.

| Width | Layout |
|---|---|
| every width | `box-sizing: border-box` everywhere, no `body` margin, a 16px base font, and nothing wider than the screen, even the long profile link at 320px |
| below 900px | one column: header, main, aside, footer, all the same width |
| from 900px | the aside is a left column about a third of the width, main is to its right, both start at the same height; header and footer span both columns |
| wide screens | the page is at most 60rem (960px) wide and centred |

Do not change the order of the HTML: on a phone and for a screen reader, the experience
comes first.

> [!TIP]
> `grid-template-areas` describes both layouts in a few lines, and a media query only swaps
> the areas. `overflow-wrap: anywhere` lets a long URL break.
