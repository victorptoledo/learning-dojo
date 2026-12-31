# One Route, Two Sides

Practice for *Typed Contract*. The server has the route `/albums/:albumId/songs/:songId`, and the client builds the address by hand. Somebody renames a part, and only production notices. Write the route **once** as a text and let both sides use it. In `route.ts`:

**`Params<R>`** is a type. It reads the names out of the text:

```ts
type P = Params<"/albums/:albumId/songs/:songId">; // { albumId: string; songId: string }
type N = Params<"/albums">;                         // {}
```

A name goes from the `:` to the next `/` or to the end. A type can look into a text: `` R extends `${infer Start}/${infer Rest}` ``.

**`buildUrl(route, params)`** is for the client. Each value goes through `encodeURIComponent`, so that `AC/DC` stays one part. An empty value, `.` or `..` would change the route: throw a `RangeError`.

**`matchUrl(route, url)`** is for the server. It returns the parameters, or `null` when the address does not fit.

- Everything from the first `?` on is not part of the route.
- Fixed parts must be the same, with their case. The number of parts must be the same, so `/albums/` is not `/albums`.
- The values are decoded. A value that is empty or cannot be decoded (`%zz`) fits nothing: `null`, no exception.

So for good values, `matchUrl(route, buildUrl(route, params))` gives `params` back. The compiler refuses a wrong name in `buildUrl`, and also a missing one.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
