Write the five functions of `site.ts`.

| Function | Does |
|---|---|
| `escapeHtml(text)` | `&`, `<`, `>`, `"` and `'` as `&amp;`, `&lt;`, `&gt;`, `&quot;` and `&#39;` |
| `embedJson(value)` | `JSON.stringify(value)` with `<`, `>`, `&`, U+2028 and U+2029 written as `<`, `>`, `&`, ` ` and ` `: still valid JSON, but `</script>` and `<!--` can no longer appear |
| `validatePost(post)` | throws an `Error` for a slug that is not lower-case words of `a-z0-9` joined by single `-` (`bad slug: SLUG`), a date that is not `YYYY-MM-DD` (`bad date in SLUG`), a blank title (`missing title in SLUG`) |
| `renderPost(post)` | validates, then the page below |
| `renderIndex(posts)` | validates every post, then the index below |

A post page, one line each, ending with a newline (`TITLE` escaped):

```html
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>TITLE</title></head><body>
<article><h1>TITLE</h1><time datetime="DATE">DATE</time>
<p>PARAGRAPH</p>                     ← one per paragraph: the body split at blank lines, trimmed, escaped, empty ones dropped
</article>
<script type="application/json" id="data">{"slug":"SLUG","tags":[...]}</script>   ← embedJson
</body></html>
```

The index: the same first two lines with the title `Blog`, then `<h1>Blog</h1>`, `<ul>`, one
`<li><a href="/posts/SLUG.html">TITLE</a> <time datetime="DATE">DATE</time></li>` per post (newest
date first, same-day posts by slug), `</ul>`, `</body></html>` and the final newline.

> [!TIP]
> Join an array of lines with `"\n"` and end it with `""`: the exact output is then easy to read
> in the code.
