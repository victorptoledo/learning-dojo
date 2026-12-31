# Click to Play

Practice for *Checkpoint 3*. An embedded player downloads a lot before anybody presses play. A **facade** is a button with a picture: the real player is
only loaded on a click. Finish the three files.

**`app.js`**: one click listener for the buttons `.play` (the page has two). A click replaces the button with

```html
<iframe title="TITLE" src="/player.html?v=ID" allow="autoplay; fullscreen" sandbox="allow-scripts"></iframe>
```

- `ID` and `TITLE` come from `data-video` and `data-title`. Build the URL with `URLSearchParams`: an id like `a&b` must arrive whole.
- Move the focus to the new `iframe`. Otherwise it is lost together with the button.
- `sandbox="allow-scripts"` without `allow-same-origin`: the player may run its code, but cannot touch your page or its cookies.

**`style.css`**: `.video` is as wide as its column with `aspect-ratio: 16 / 9`, and its button, image or iframe fills it. The space is the same before the picture,
before the click and after it, so nothing on the page moves.

**`_headers`**: for `/*` add a `Content-Security-Policy` with `default-src 'self'`, `frame-src 'self'`, `object-src 'none'`, `base-uri 'none'` and
`frame-ancestors 'self'`. The page must work under it.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
