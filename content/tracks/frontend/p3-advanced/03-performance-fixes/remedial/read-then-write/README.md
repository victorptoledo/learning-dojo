# Read, Then Write

Practice for *Performance Fixes*. Two functions in **`app.js`** work, but they are slow for the same reason: they make the browser do the
same work again and again. Keep what they do and change how. The names and the parameters stay.

**1. `equalHeights(cards)`** makes all cards as tall as the tallest one. The starter reads `offsetHeight` of a card, then writes a height, then reads
the next card. After a write, a read must wait for a new **layout** of the page: a *forced reflow* for every card.

- First remove the old heights (`style.height = ""`), then read **all** heights, then write **all** heights.
- So no read comes after a write of a height, except the first read after the reset.

**2. `showRows(list, names)`** replaces the content of the list with one `<li>` per name. The starter adds them one by one with `innerHTML +=`, which throws
all the rows away and parses them again for every name.

- Build the `<li>`s first and put them in the page with **one** call: `list.replaceChildren(...items)`.
- A name is text. With `innerHTML` it was also a security hole.

The tests record every read and every write in order, and count the changes that a `MutationObserver` sees.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
