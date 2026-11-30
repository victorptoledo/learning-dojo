Add `build(posts, outDir) -> Promise<BuildReport>` and `export const MANIFEST = ".manifest.json"`.
`BuildReport` is `{ written: string[]; unchanged: string[]; removed: string[] }`, each sorted.

1. Validate every post and refuse two posts with one slug (`duplicate slug: SLUG`), **before**
   writing anything.
2. The pages are `index.html` and `posts/SLUG.html` for each post, rendered by stage 1; paths in
   the report and the manifest use `/`.
3. Read the previous manifest in `outDir` (none on a first build): a JSON object from each page
   path to the SHA-256 hex digest of its content.
4. Write a page only when its digest differs from the manifest's or its file is missing
   (`written`); otherwise do not touch it, so its modification time stays (`unchanged`).
5. Delete the pages the previous manifest has and this build does not (`removed`).
6. Write the new manifest. Create folders as needed, `outDir` included.

> [!TIP]
> Hashing the content, not comparing times, is what makes a rebuild after `git clone` (where
> every file is new) cheap the second time.
