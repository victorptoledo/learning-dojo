// A pre-rendered blog: HTML rendering, a static build, incremental regeneration and the server.
// The README of each stage lists the rules.

export interface Post {
  slug: string;
  title: string;
  date: string;
  body: string;
  tags: string[];
}

// --- stage 1: rendering ----------------------------------------------------------------------

export function escapeHtml(text: string): string {
  return text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

export function embedJson(value: unknown): string {
  return JSON.stringify(value)
    .replace(/</g, "\\u003c")
    .replace(/>/g, "\\u003e")
    .replace(/&/g, "\\u0026")
    .replace(/\u2028/g, "\\u2028")
    .replace(/\u2029/g, "\\u2029");
}

export function validatePost(post: Post): void {
  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(post.slug)) {
    throw new Error(`bad slug: ${post.slug}`);
  }
  if (!/^\d{4}-\d{2}-\d{2}$/.test(post.date)) {
    throw new Error(`bad date in ${post.slug}`);
  }
  if (post.title.trim() === "") {
    throw new Error(`missing title in ${post.slug}`);
  }
}

export function renderPost(post: Post): string {
  validatePost(post);
  const paragraphs = post.body
    .split(/\n\s*\n/)
    .map((part) => part.trim())
    .filter((part) => part !== "")
    .map((part) => `<p>${escapeHtml(part)}</p>`);
  return [
    "<!doctype html>",
    `<html lang="en"><head><meta charset="utf-8"><title>${escapeHtml(post.title)}</title></head><body>`,
    `<article><h1>${escapeHtml(post.title)}</h1><time datetime="${post.date}">${post.date}</time>`,
    ...paragraphs,
    "</article>",
    `<script type="application/json" id="data">${embedJson({ slug: post.slug, tags: post.tags })}</script>`,
    "</body></html>",
    "",
  ].join("\n");
}

export function renderIndex(posts: Post[]): string {
  posts.forEach(validatePost);
  const sorted = [...posts].sort((a, b) => b.date.localeCompare(a.date) || a.slug.localeCompare(b.slug));
  return [
    "<!doctype html>",
    `<html lang="en"><head><meta charset="utf-8"><title>Blog</title></head><body>`,
    "<h1>Blog</h1>",
    "<ul>",
    ...sorted.map(
      (post) =>
        `<li><a href="/posts/${post.slug}.html">${escapeHtml(post.title)}</a> <time datetime="${post.date}">${post.date}</time></li>`,
    ),
    "</ul>",
    "</body></html>",
    "",
  ].join("\n");
}
