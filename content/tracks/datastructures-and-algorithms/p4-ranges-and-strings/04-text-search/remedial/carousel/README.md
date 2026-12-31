# The Carousel

Practice for *Text Search*. The letters of a sign go around in a circle: `carousel`, `arouselc`, `rouselca`. Write two methods of `Carousel`, both in **O(n)**.

**`int turned(String text, String shown)`**: the smallest number of steps to the left that turn `text` into `shown`, or `-1` when that is not possible.

```text
turned("carousel", "rouselca") → 2
turned("abab", "baba")         → 1     (3 works too)
turned("abc", "acb")           → -1
turned("", "")                 → 0
```

All turned versions of a text are inside the text written twice: `carouselcarousel`. So this is a search for `shown` in `text + text`. `String.contains` and `indexOf` start again at every position, and with `aaaa…ab` they need O(n²). Use the prefix function
of **KMP**.

**`String shortestSign(String text)`**: the shortest text that ends with `text` and starts with it too, without being the text itself. The two can overlap:

```text
shortestSign("abcab") → "abcabcab"
shortestSign("abc")   → "abcabc"
shortestSign("aa")    → "aaa"
shortestSign("")      → ""
```

How long is the longest end of the text that is also its start? The last value of the prefix function knows.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
