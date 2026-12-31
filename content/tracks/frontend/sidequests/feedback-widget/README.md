# Sidequest: Feedback widget

Lumen's feedback form needs a star rating, and three other teams will reuse it. A component
in a design system has to behave like a built-in control: keyboard, screen readers, forms,
theming, pages without JavaScript, and errors you hear about before users complain. You build
`<star-rating>` as a standard **web component**, with no framework, in five stages:

1. **Element:** a custom element with a shadow root and an accessible, keyboard-operable
   radio group; `value` and `max` as attributes and properties; a `change` event.
2. **Form control:** form association with `ElementInternals`: the value is submitted,
   `required` validates, reset and `disabled` work.
3. **Theming:** custom properties, `::part()` and custom states (`:state(rated)`), a visible
   focus ring and forced-colours support.
4. **Progressive enhancement:** a `<select>` inside the element is the control until the
   component upgrades, so the form works without JavaScript.
5. **Production:** `report.js` sends uncaught errors and unhandled rejections to
   `/api/errors`, without personal data, once each, at most five per page.

How it is checked:

- The tests open `index.html` in headless Chromium (`dojo-web`), reach into the open shadow
  root, use the keyboard, submit the form to a fake `/api/feedback` and read what was sent,
  run axe-core and html-validate, and turn JavaScript off.
- Keep the ids, labels and texts of the starter: the tests look for them.
- Try it with `docker run --rm -p 127.0.0.1:8080:8080 -v "${PWD}:/work" dojo-web serve`.

When you are done, `[A]` copies a review prompt: ask an AI how your component would be used
from React and from a server-rendered page, and what you would put in its documentation.
