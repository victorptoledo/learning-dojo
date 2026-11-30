import assert from "node:assert/strict";
import { test } from "node:test";
import { embedJson, escapeHtml, renderIndex, renderPost, validatePost } from "../site.ts";
import { CACHING, HELLO, OLDER, post } from "./posts.ts";

test("text is escaped for HTML, quotes included", () => {
  assert.equal(escapeHtml(`<a href="x">Tom & 'Jerry'</a>`), "&lt;a href=&quot;x&quot;&gt;Tom &amp; &#39;Jerry&#39;&lt;/a&gt;");
});

test("JSON for a script tag cannot close the tag or open a comment", () => {
  const text = embedJson({ note: "</script><!-- & \u2028" });
  assert.equal(text, '{"note":"\\u003c/script\\u003e\\u003c!-- \\u0026 \\u2028"}');
  assert.deepEqual(JSON.parse(text), { note: "</script><!-- & \u2028" });
});

test("a post renders as one exact page", () => {
  assert.equal(
    renderPost(HELLO),
    [
      "<!doctype html>",
      '<html lang="en"><head><meta charset="utf-8"><title>Hello, world</title></head><body>',
      '<article><h1>Hello, world</h1><time datetime="2026-03-01">2026-03-01</time>',
      "<p>First post.</p>",
      "<p>It has two paragraphs &amp; a &lt;b&gt;tag&lt;/b&gt;.</p>",
      "</article>",
      '<script type="application/json" id="data">{"slug":"hello-world","tags":["news"]}</script>',
      "</body></html>",
      "",
    ].join("\n"),
  );
});

test("the hydration data of a post survives a hostile tag", () => {
  const html = renderPost(post({ tags: ["</script><script>alert(1)</script>"] }));
  assert.equal(html.match(/<\/script>/g)?.length, 1, "the data closed its script tag early");
  const data = html.match(/<script type="application\/json" id="data">(.*)<\/script>/)?.[1] ?? "";
  assert.deepEqual(JSON.parse(data).tags, ["</script><script>alert(1)</script>"]);
});

test("blank lines split paragraphs and empty ones disappear", () => {
  const html = renderPost(post({ body: "\n\none\n  \n\n two \n\n" }));
  assert.ok(html.includes('2026-03-01</time>\n<p>one</p>\n<p>two</p>\n</article>'));
});

test("the index lists the newest posts first, same-day posts by slug", () => {
  const html = renderIndex([HELLO, CACHING, OLDER]);
  assert.equal(
    html,
    [
      "<!doctype html>",
      '<html lang="en"><head><meta charset="utf-8"><title>Blog</title></head><body>',
      "<h1>Blog</h1>",
      "<ul>",
      '<li><a href="/posts/caching-101.html">Caching &quot;101&quot;</a> <time datetime="2026-04-12">2026-04-12</time></li>',
      '<li><a href="/posts/an-older-note.html">An older note</a> <time datetime="2026-03-01">2026-03-01</time></li>',
      '<li><a href="/posts/hello-world.html">Hello, world</a> <time datetime="2026-03-01">2026-03-01</time></li>',
      "</ul>",
      "</body></html>",
      "",
    ].join("\n"),
  );
});

test("an empty blog has an empty list", () => {
  assert.ok(renderIndex([]).includes("<ul>\n</ul>"));
});

test("broken posts are refused with the slug in the message", () => {
  assert.throws(() => validatePost(post({ slug: "Hello World" })), { message: "bad slug: Hello World" });
  assert.throws(() => validatePost(post({ slug: "trailing-" })), { message: "bad slug: trailing-" });
  assert.throws(() => validatePost(post({ slug: "../etc" })), { message: "bad slug: ../etc" });
  assert.throws(() => validatePost(post({ date: "1 March 2026" })), { message: "bad date in hello-world" });
  assert.throws(() => validatePost(post({ title: "  " })), { message: "missing title in hello-world" });
  assert.throws(() => renderPost(post({ slug: "" })), { message: "bad slug: " });
  assert.throws(() => renderIndex([HELLO, post({ slug: "x", date: "" })]), { message: "bad date in x" });
});
