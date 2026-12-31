# How Big Is a Picture?

Practice for *Media and MCP*. For a model, a picture is tokens too, and large ones are made smaller before the model sees them. So shrink them yourself: it is faster, and you know what is lost. Every provider has its own numbers. Here we use these: a token is a tile of 28 × 28 pixels, the longest edge is at most 1,568 pixels, and a picture has at most 1,568 tokens. Write `pictures.py`.

- **`tokens(width, height) -> int`**: the number of tiles, `ceil(width / 28) * ceil(height / 28)`.
- **`fit(width, height) -> tuple[int, int]`**: the largest size with the same shape that the model takes. Never larger than the original. Go through whole numbers for the **longer** edge, from the original size (at most 1,568) down. The shorter edge is `max(1, round(shorter * longer_new / longer))`. The first size with at most 1,568 tokens
  wins.
- **`strips(width, height, overlap=56) -> list[tuple[int, int, int, int]]`** for a long screenshot of a web page. `fit` would make its text too small to read. So cut it into pieces from top to bottom, as boxes `(left, top, right, bottom)`:
  - each piece has the full width and a height of at most 1,568 pixels, and at most 1,568 tokens;
  - each piece is as high as possible, and the next one begins `overlap` pixels before the end of the one before, so that a line on the border is readable once;
  - the last one ends at the bottom;
  - a width of more than 1,568 pixels: `ValueError`, shrink it first.
- **`price(sizes, dollars_per_million) -> float`**: what these pictures cost after `fit`.

Width and height are at least 1, or it is a `ValueError` in the first three functions.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
