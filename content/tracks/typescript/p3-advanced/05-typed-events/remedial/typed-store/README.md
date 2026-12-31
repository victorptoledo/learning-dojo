# Typed Store

Practice for *Typed Events*. `TypedStore<State>` holds one object and tells watchers when a
property changes:

```ts
const store = new TypedStore({ name: "Ada", score: 0 });
store.watch("score", (value, previous) => console.log(previous, "->", value)); // two numbers
store.set("score", 10);
store.set("score", "10");   // does not compile
store.watch("age", ...);    // does not compile
```

The starter's methods take `string` and `unknown`. Write the bodies **and** make the signatures
precise, with a type parameter `K extends keyof State` on each method and values of type
`State[K]`.

| Member | Does |
| --- | --- |
| `new TypedStore(initial)` | Copies the initial state: a later change to `initial` does not reach the store |
| `get(key)` | The current value |
| `set(key, value)` | Stores the value. When it differs from the old one (`Object.is`), calls the watchers of **that key** with `(value, previous)`, in the order they were added |
| `watch(key, watcher)` | Adds a watcher and returns a function that removes it |

`Watchers<State>` is a type: one **optional** property per string key, named `on`, the capitalized
key and `Change`. For the state above it is
`{ onNameChange?: (value: string) => void; onScoreChange?: (value: number) => void }`. Use a
mapped type with key remapping (`as`) and `Capitalize`.

Storing the watchers of all keys in one private `Map` needs one cast. Keep it in a single private
place, so the public methods stay fully typed.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
