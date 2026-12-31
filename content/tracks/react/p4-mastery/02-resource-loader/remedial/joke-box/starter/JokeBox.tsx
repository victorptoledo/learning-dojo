import type { ReactNode } from "react";

export function Joke(_props: { promise: Promise<string> }): ReactNode {
  throw new Error("todo: write Joke");
}

export function JokeBox(_props: { loadJoke: () => Promise<string> }): ReactNode {
  throw new Error("todo: write JokeBox");
}
