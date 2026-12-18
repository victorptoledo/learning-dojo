`GET /api/reviews` answers an array of `{ "id", "author", "rating" (1 to 5), "body" }`, up to
5000 of them. Write `app.js`.

**One article per review**, inside `#reviews` (a `role="feed"` that scrolls, 30rem tall):

```html
<article class="review" aria-posinset="1" aria-setsize="5000" aria-labelledby="review-17">
  <h3 id="review-17">Marta</h3>
  <p class="rating"><span aria-hidden="true">★★★★★</span><span class="visually-hidden"> 5 out of 5 stars</span></p>
  <div class="body">Warm light, no flicker.</div>
</article>
```

Author and body are text from strangers: set them with `textContent`.

**Only the rows in view.** Creating 5000 articles makes style, layout and memory cost grow
with the list. Instead:

- Put one empty sizer element in the feed, `reviews.length × 120` px tall, so the scrollbar
  is right.
- Position each article at `top: index × 120px` (the CSS makes them absolute and 120 px tall).
- Render the rows from `floor(scrollTop / 120)` to the bottom of the feed, plus a few extra
  on each side (at most 20 articles in all), and render again on `scroll`, at most once a
  frame (`requestAnimationFrame`, with a passive listener).

**Status** (`#reviews-status`, a live region): `5000 reviews, average 3.0 out of 5` (one
decimal; `1 review, ...` for one), `No reviews yet.` for none, or
`Reviews are unavailable right now.` when the request fails. The feed has `aria-busy="true"`
until the reviews arrive (or fail), then `"false"`.

> [!TIP]
> `replaceChildren(sizer, ...rows)` swaps the window in one DOM operation. Setting
> `element.style.top` is fine even under a strict CSP: it is the `style="..."` attribute in
> HTML that a CSP blocks, not the CSSOM.
