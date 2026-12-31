import { TypedStore, type Watchers } from "../store.ts";
import type { Equal, Expect } from "./expect.ts";

type State = { name: string; score: number };
declare const store: TypedStore<State>;

export function checks(): void {
  // test: get knows the type of each value
  const score = store.get("score");
  type _Score = Expect<Equal<typeof score, number>>;
  const typed: _Score = true;
  console.assert(typed);

  // test: get refuses an unknown key
  // @ts-expect-error: "age" is not in the state
  store.get("age");

  // test: set refuses a value of another type
  // @ts-expect-error: the score is a number
  store.set("score", "10");

  // test: a watcher receives the type of its key
  store.watch("name", (value, previous) => {
    const both: [string, string] = [value, previous];
    console.assert(both);
  });
  // @ts-expect-error: a name is a string
  store.watch("name", (value: number) => console.log(value));
}

// test: Watchers has one optional handler per key
export type StateWatchers = Expect<
  Equal<
    Watchers<State>,
    { onNameChange?: (value: string) => void; onScoreChange?: (value: number) => void }
  >
>;
