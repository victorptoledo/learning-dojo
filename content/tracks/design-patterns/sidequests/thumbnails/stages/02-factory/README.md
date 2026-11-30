Add `Resizer` (an interface with `Image resize(Image image, int maxSize)`, so a lambda can be
one) and `Resizers.forFormat(String format)`, the factory.

## How every resizer fits an image

The longer side must fit in `maxSize`, the shape stays, and images are never enlarged. When
the longer side is bigger than `maxSize`, each side becomes `side * maxSize / longer` in
**integer** arithmetic (rounded down), and at least 1. The result keeps the image's format.
A `maxSize` below 1 is an `IllegalArgumentException`.

| Format | Also |
|---|---|
| `png` | nothing more |
| `jpeg` (or `jpg`) | both sides rounded down to an even number, at least 2 (JPEG encodes colour in 2×2 blocks) |
| `webp` | a `maxSize` above 16383 is an `IllegalArgumentException` (the format's limit) |

`forFormat` ignores case, returns the **same instance** every time for a format (`jpg` and
`jpeg` share one), and refuses any other format with
`IllegalArgumentException("no resizer for FORMAT")`.

> [!TIP]
> A `Map` from format to a resizer built once is the whole factory; the callers never write
> `new` or a `switch` on formats.
