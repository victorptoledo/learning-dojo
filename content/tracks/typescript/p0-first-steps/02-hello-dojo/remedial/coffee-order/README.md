# Coffee Order

Practice for *Hello, Dojo*. Write two functions in `coffee.ts`.

| Function | Does |
| --- | --- |
| `coffee(size?, options?)` | Returns `"One <size> coffee, please."`. The size is trimmed and in lower case; when it is missing or blank, use `medium`. With `{ milk: true }` it is `"One <size> coffee with milk, please."` |
| `main(argv, log?)` | Prints one order **per size** in `argv` with `log` (default `console.log`) and returns `0`. The word `--milk`, anywhere, adds milk to every order and is not a size. Without sizes it prints nothing and returns `1` |

```ts
coffee();                          // "One medium coffee, please."
coffee(" Large ");                 // "One large coffee, please."
coffee("small", { milk: true });   // "One small coffee with milk, please."
main(["small", "large", "--milk"]) // prints two lines, returns 0
```

Run the visible test with `npm test` after `npm install`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
