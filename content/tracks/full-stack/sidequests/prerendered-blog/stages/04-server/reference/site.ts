// A pre-rendered blog: HTML rendering, a static build, incremental regeneration and the server.
// The README of each stage lists the rules.
import { createHash } from "node:crypto";
import { mkdir, readFile, rm, stat, writeFile } from "node:fs/promises";
import { createServer, type Server } from "node:http";
import { dirname, join } from "node:path";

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

// --- stage 2: the static build -----------------------------------------------------------------

export interface BuildReport {
  written: string[];
  unchanged: string[];
  removed: string[];
}

export const MANIFEST = ".manifest.json";

function sha256(text: string): string {
  return createHash("sha256").update(text).digest("hex");
}

async function exists(path: string): Promise<boolean> {
  try {
    await stat(path);
    return true;
  } catch {
    return false;
  }
}

export async function build(posts: Post[], outDir: string): Promise<BuildReport> {
  const seen = new Set<string>();
  for (const post of posts) {
    validatePost(post);
    if (seen.has(post.slug)) {
      throw new Error(`duplicate slug: ${post.slug}`);
    }
    seen.add(post.slug);
  }
  const pages = new Map<string, string>([["index.html", renderIndex(posts)]]);
  for (const post of posts) {
    pages.set(`posts/${post.slug}.html`, renderPost(post));
  }
  let previous: Record<string, string> = {};
  try {
    previous = JSON.parse(await readFile(join(outDir, MANIFEST), "utf8")) as Record<string, string>;
  } catch {
    previous = {};
  }
  const report: BuildReport = { written: [], unchanged: [], removed: [] };
  const manifest: Record<string, string> = {};
  for (const [path, html] of pages) {
    const hash = sha256(html);
    manifest[path] = hash;
    const file = join(outDir, path);
    if (previous[path] === hash && (await exists(file))) {
      report.unchanged.push(path);
      continue;
    }
    await mkdir(dirname(file), { recursive: true });
    await writeFile(file, html);
    report.written.push(path);
  }
  for (const path of Object.keys(previous)) {
    if (!pages.has(path)) {
      await rm(join(outDir, path), { force: true });
      report.removed.push(path);
    }
  }
  await mkdir(outDir, { recursive: true });
  await writeFile(join(outDir, MANIFEST), JSON.stringify(manifest, null, 2) + "\n");
  report.written.sort();
  report.unchanged.sort();
  report.removed.sort();
  return report;
}

// --- stage 3: incremental regeneration ----------------------------------------------------------

export interface Rendered {
  html: string;
  tags: string[];
}

export type Renderer = (path: string) => Promise<Rendered | null>;

export interface Served {
  status: 200 | 404;
  html: string;
  cache: "MISS" | "HIT" | "STALE";
}

interface Entry {
  html: string;
  tags: string[];
  renderedAt: number;
  stale: boolean;
}

export class Isr {
  readonly revalidateSeconds: number;
  private readonly render: Renderer;
  private readonly now: () => number;
  private readonly entries = new Map<string, Entry>();
  private readonly first = new Map<string, Promise<Entry | null>>();
  private readonly background = new Map<string, Promise<void>>();

  constructor(render: Renderer, now: () => number, revalidateSeconds: number) {
    this.render = render;
    this.now = now;
    this.revalidateSeconds = revalidateSeconds;
  }

  async get(path: string): Promise<Served> {
    const entry = this.entries.get(path);
    if (entry === undefined) {
      let pending = this.first.get(path);
      if (pending === undefined) {
        pending = this.fresh(path).finally(() => this.first.delete(path));
        this.first.set(path, pending);
      }
      const made = await pending;
      return made === null ? { status: 404, html: "", cache: "MISS" } : { status: 200, html: made.html, cache: "MISS" };
    }
    if (!entry.stale && this.now() < entry.renderedAt + this.revalidateSeconds * 1000) {
      return { status: 200, html: entry.html, cache: "HIT" };
    }
    if (!this.background.has(path)) {
      const job = this.fresh(path)
        .then(
          () => undefined,
          () => undefined,
        )
        .finally(() => this.background.delete(path));
      this.background.set(path, job);
    }
    return { status: 200, html: entry.html, cache: "STALE" };
  }

  revalidateTag(tag: string): number {
    let marked = 0;
    for (const entry of this.entries.values()) {
      if (entry.tags.includes(tag)) {
        entry.stale = true;
        marked++;
      }
    }
    return marked;
  }

  async settled(): Promise<void> {
    while (this.background.size > 0) {
      await Promise.all([...this.background.values()]);
    }
  }

  private async fresh(path: string): Promise<Entry | null> {
    const rendered = await this.render(path);
    if (rendered === null) {
      this.entries.delete(path);
      return null;
    }
    const entry: Entry = { html: rendered.html, tags: [...rendered.tags], renderedAt: this.now(), stale: false };
    this.entries.set(path, entry);
    return entry;
  }
}

// --- stage 4: the server -----------------------------------------------------------------------

export function etagOf(html: string): string {
  return `"${sha256(html).slice(0, 16)}"`;
}

export function createSite(isr: Isr, secret: string): Server {
  return createServer((req, res) => {
    const url = new URL(req.url ?? "/", "http://site.test");
    const json = (status: number, body: unknown) => {
      res.writeHead(status, { "content-type": "application/json" });
      res.end(JSON.stringify(body));
    };
    if (url.pathname === "/api/revalidate") {
      if (req.method !== "POST") {
        res.writeHead(405, { allow: "POST" });
        res.end();
        return;
      }
      if (req.headers["x-revalidate-secret"] !== secret) {
        json(401, { error: "unauthorized" });
        return;
      }
      const tag = url.searchParams.get("tag");
      if (tag === null || tag === "") {
        json(400, { error: "tag is required" });
        return;
      }
      json(200, { revalidated: isr.revalidateTag(tag) });
      return;
    }
    if (req.method !== "GET" && req.method !== "HEAD") {
      res.writeHead(405, { allow: "GET, HEAD" });
      res.end();
      return;
    }
    isr.get(url.pathname).then(
      (served) => {
        if (served.status === 404) {
          res.writeHead(404, { "content-type": "text/html; charset=utf-8", "x-cache": served.cache });
          res.end("<h1>Not found</h1>\n");
          return;
        }
        const etag = etagOf(served.html);
        const headers = {
          "content-type": "text/html; charset=utf-8",
          "cache-control": `public, s-maxage=${isr.revalidateSeconds}, stale-while-revalidate=${isr.revalidateSeconds * 10}`,
          etag,
          "x-cache": served.cache,
        };
        if (req.headers["if-none-match"] === etag) {
          res.writeHead(304, headers);
          res.end();
          return;
        }
        res.writeHead(200, headers);
        res.end(req.method === "HEAD" ? undefined : served.html);
      },
      () => {
        res.writeHead(500, { "content-type": "text/plain" });
        res.end("render failed\n");
      },
    );
  });
}
