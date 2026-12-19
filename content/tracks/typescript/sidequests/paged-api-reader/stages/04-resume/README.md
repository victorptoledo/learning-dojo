A sync of a million items stops: a deploy, a crash, a laptop lid. Let it resume.

```ts
interface Checkpoint { cursor: string | undefined; done: number; finished: boolean }
interface Resumable<T> { item: T; checkpoint: Checkpoint }

resumable<T>(fetchPage, from?: Checkpoint, signal?: AbortSignal): AsyncGenerator<Resumable<T>, CrawlStats, undefined>
```

Each item comes with the checkpoint **after** it: the cursor of the page to fetch again and how
many of its items are done. After the last item of a page, the checkpoint already points to the
next page with `done: 0`; after the very last item it is `finished: true`. A checkpoint is plain
data, so it survives `JSON.stringify` into a file and `JSON.parse` back.

- From a checkpoint, the run fetches `cursor`, skips `done` items and goes on: exactly the items
  after the saved one, no duplicate and none missed. From a finished checkpoint it fetches
  nothing.
- A `done` that is not a non-negative integer is a `RangeError` at the start; a `done` larger
  than the page it points to (the data changed) is an `Error` saying
  `checkpoint skips 3 items but the page has 1`.
- The stats count what this run fetched and yielded. The signal works as in `paginate`.

Why item-level checkpoints rather than page-level ones? Stop after item 2 of a page of 100 and
see what each would make you do again.
