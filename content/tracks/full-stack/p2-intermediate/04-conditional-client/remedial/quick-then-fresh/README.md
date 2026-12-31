# Quick, Then Fresh

Practice for *Conditional Client*. You go back to a list that you saw a minute ago, and there is a spinner again. Why? The old list was fine for the first half second. This idea is called **stale-while-revalidate**, and all big data libraries have it. Write `QueryCache` in `cache.ts`:

```ts
new QueryCache(load: (key: string) => Promise<T>, freshMs: number, now?: () => number)
```

| Method | What it does |
| --- | --- |
| `get(key)` | returns `{ data, error, loading }` **at once**. When there is no data, or the data is not fresh any more, it also starts loading in the background |
| `subscribe(key, listener)` | calls the listener after every change of this key. It returns a function that ends this |
| `invalidate(key)` | the data is old now, for example after a `POST`. When somebody has subscribed, load at once. Otherwise the next `get` does it |

- Data is fresh for less than `freshMs` after it came. At exactly `freshMs` it is old.
- Never two loads for the same key at the same time: a `get` during a load only returns the state. `loading` is true as long as one runs, also when there is old data.
- A change is: a load starts, a load ends. The listener gets nothing. It asks with `get`. A `get` in a listener must not begin a loop.
- When a load fails, `error` has the reason, and the **old data stays**. The next `get` tries again, but not earlier than `freshMs` after the failure: nobody wants a request for every key press. A good answer sets `error` to `undefined`.
- An `invalidate` **during** a load: the answer that comes can be from before the change. Take it, but as old data, and load again right after it when somebody has subscribed.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
