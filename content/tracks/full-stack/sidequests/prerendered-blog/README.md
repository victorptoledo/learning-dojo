# Sidequest: Pre-rendered blog

Rendering a page on every request wastes the server; rendering it once at build time leaves it
out of date. Frameworks hide the middle ground (static generation, incremental regeneration,
on-demand revalidation) behind a config flag. You build it yourself in `site.ts`, in four
stages:

1. **Rendering:** posts and an index rendered to exact HTML, text escaped, and hydration data
   embedded so that no post can close its `<script>` tag.
2. **A static build:** pages written to a folder with a manifest of hashes, so a rebuild writes
   only what changed and removes what was deleted.
3. **Incremental regeneration:** pages cached for a while, then served stale while one refresh
   runs in the background, and made stale at once by tag.
4. **The server:** `node:http` with `Cache-Control`, `ETag` and `304`, and a revalidation hook
   that needs a secret.

How it is checked:

- TypeScript on `node:test`, checked by `tsc` with the strict settings of the starter.
- The tests build into temporary folders and read the files, their modification times and the
  manifest; the regeneration stage gets a renderer the tests drive (held, failing, deleted
  pages) and a clock function; the server stage calls it with `fetch` on a random port.
- Node.js only, no packages. `tests/` is yours too.

When you are done, `[A]` copies a review prompt: ask an AI what a CDN in front of this server
changes, and which header tells it what.
