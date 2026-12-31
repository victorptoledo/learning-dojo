# One Page for All

Practice for *Checkpoint 2*. Some pages are the same for everybody: a recipe, a price list. It is a waste to build them for each visitor. Other pages say "Hello Ada". If one of these lands in the shared cache, Bob reads Ada's address. Write `Pages(Clock clock)`, the part of a framework that decides this.

`void page(String path, Mode mode, Duration fresh, Renderer renderer)` adds a page. A `Renderer` gets the user, or `null`, and returns the HTML.

| `Mode` | Meaning |
| --- | --- |
| `STATIC` | built **once**, at the first visit, and then never again until `rebuild`. `fresh` is ignored |
| `SHARED` | built, kept for `fresh`, and then built again at the next visit (exactly at the end it is old) |
| `PERSONAL` | built for every request, never kept |

**`Response get(String path, String user)`** returns `Response(status, html, cacheControl)`:

- `STATIC`: `public, max-age=0, s-maxage=31536000`;
- `SHARED` with 60 seconds: `public, max-age=0, s-maxage=60`;
- `PERSONAL`: `private, no-store`. Without a user it is `401` with an empty text, and nothing is built;
- an unknown path: `404`, an empty text and `no-store`.

The renderer of a `STATIC` or `SHARED` page **always gets `null`** as the user, also when somebody is logged in. So it cannot make the mistake.

When the renderer of a `SHARED` page throws a `RuntimeException` and there is an old version, answer with this **old version** (status `200`, `cacheControl` `no-store`), and try again at the next visit. In all other cases a renderer that throws means `500`, an empty text and `no-store`.

**`void rebuild(String path)`** throws the kept version away, for example after somebody changed the recipe. An unknown path: nothing happens.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
