# Playlist

Practice for *Lazy Sequences*. Write four lazy helpers in `playlist.ts`. Each returns a generator
that takes a song from its source only when it is asked for one.

| Function | Gives |
| --- | --- |
| `loop(items, times = Infinity)` | The items of an **array**, again and again, `times` times. An empty array gives nothing, even forever. A `times` that is negative or `NaN` throws a `RangeError` **when `loop` is called** |
| `numbered(source, start = 1)` | `[1, first]`, `[2, second]`, ... typed as `[number, T]` tuples |
| `takeWhile(source, test)` | The items up to, and not including, the first one that fails the test. It then **closes** the source and pulls nothing more. With a type guard `(x): x is S` the result is narrowed to `S`: add an overload |
| `unique(source)` | Each different item once, the first time it appears (compared as a `Set` does) |

```ts
[...loop(["a", "b"], 2)];                    // ["a", "b", "a", "b"]
[...numbered(["a", "b"])];                   // [[1, "a"], [2, "b"]]
[...takeWhile([1, 2, 9, 1], (n) => n < 5)];  // [1, 2]
```

A generator's body, its checks included, runs only on the first `next()`. To fail at the call, put
the check in an ordinary function that returns the generator.

Leaving a `for...of` loop early (`return`, `break`) closes its source for you.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
