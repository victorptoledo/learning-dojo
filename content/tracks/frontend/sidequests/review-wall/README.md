# Sidequest: Review wall

The Lumen desk lamp has 5000 reviews, and the product page has to show every one of them on a
mid-range phone without freezing, without running anything a reviewer typed, and without
making every visitor download code only a few will use. You build it in four stages:

1. **Feed:** a virtualized list. The feed scrolls through 5000 rows but keeps only the dozen
   in view in the DOM, as an ARIA `feed` a screen reader can walk.
2. **Trusted HTML:** reviews arrive as HTML. Your allowlist sanitizer keeps a few tags, and
   a strict Content-Security-Policy with **Trusted Types** makes every other path to
   `innerHTML` throw.
3. **Lazy statistics:** a ratings table in its own module, loaded with `import()` the first
   time someone opens it.
4. **Search:** debounced, accent-insensitive search over authors and text, with the feed and
   the statistics following the results.

How it is checked:

- The tests open the page in headless Chromium (`dojo-web`), answer `/api/reviews` from a
  fake server, scroll the feed, read the DOM, the response headers and the requests the page
  made, and run axe-core and html-validate.
- Rows are 120 px tall (`7.5rem`, the starter's CSS): the tests scroll to `index × 120`.
- Keep the starter's ids and texts: the tests look for them.
- Try it with `docker run --rm -p 8080:8080 -v "${PWD}:/work" dojo-web serve`.

When you are done, `[A]` copies a review prompt: ask an AI what your feed does for a keyboard
user who tabs into it, and how variable row heights would change your design.
