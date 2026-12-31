# The Desk Lamp

Practice for *Hello, Dojo*. A page with a lamp and one button that turns it on and off.

**`index.html`**: fill in the `<body>`.

- One `<main id="room">` with an `<h1>` that says `Desk lamp`.
- `<p id="state">The lamp is off.</p>`
- `<button type="button" id="switch">Turn on</button>`

**`style.css`**: when the main element has the class `lit`, its background is `rgb(255, 243, 176)`. Without the class it is
`rgb(38, 38, 38)`, with white text. In both states the text must be easy to read, so set the text color too.

**`app.js`**: every click changes the state.

| State | `#room` | `#state` | The button |
| --- | --- | --- | --- |
| off | no class `lit` | `The lamp is off.` | `Turn on` |
| on | class `lit` | `The lamp is on.` | `Turn off` |

The HTML describes the page, the CSS decides how it looks, and the JavaScript only changes the class and the words. Do not set
colors from JavaScript.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
