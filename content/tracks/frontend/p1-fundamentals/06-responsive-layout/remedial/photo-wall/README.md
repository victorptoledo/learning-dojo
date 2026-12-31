# The Photo Wall

Practice for *Responsive Layout*. In that kata you chose the number of columns for each width. Here the grid chooses it. Write
**`style.css`** and leave `index.html` as it is. Do not write any `@media`.

| What | Rule |
| --- | --- |
| `.wall` | a grid with a `1rem` gap. Every column is at least `12rem` wide, and the columns share the rest of the space equally. As many columns as fit |
| on a very narrow screen | a wall narrower than `12rem` has one column as wide as the wall, without a horizontal scrollbar |
| `.wall img` | fills its column, always **square**, cut and not stretched (`aspect-ratio` and `object-fit: cover`) |
| `.wide` | the photo with this class takes the whole first row, at `16 / 6` instead of square |
| `.bar` | the bar with the title stays at the top of the window while the page scrolls |

The starter already has a small reset. The column definition is one line: `repeat(auto-fill, minmax(…, 1fr))`. A plain `12rem` as
the minimum breaks the second rule; `min(12rem, 100%)` does not.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
