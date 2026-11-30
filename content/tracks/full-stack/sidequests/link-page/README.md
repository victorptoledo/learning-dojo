# Sidequest: Link page

One page with your name and your links, the kind people put in their bio. Small, but it has
everything a full-stack feature has: a contract, a server that enforces it, a page that
renders data it did not write, and a form that shows the server's errors where they belong.
Three stages, from an empty folder:

1. **The API** (`links.ts`, TypeScript on `node:http`, checked on `dojo-node`): the page as
   one resource, validated as a whole, with RFC 9457 problem details and a click counter.
2. **The public page** (`index.html` and `page.js`, checked in a browser on `dojo-web`): the
   links rendered safely, with a click counted before the browser leaves.
3. **The editor** (`edit.html` and `edit.js`, on `dojo-web`): load, edit, reorder and save
   the page, and show each error the API returns under its field.

How it is checked:

- Each stage keeps the tests of the stages before it, on their own image: on stage 3 the API
  tests still run on `dojo-node` while the pages run in Chromium on `dojo-web`.
- The browser tests do not start your server: they serve your files with a **fake API**
  that follows the contract of stage 1 exactly. Keep to the contract and the two halves fit;
  run `npm start` and open the pages through the same origin to try them for real.
- No framework: `node:http`, the DOM and `fetch`.

When you are done, `[A]` copies a review prompt: ask an AI what changes when two people edit
the page at the same time.
