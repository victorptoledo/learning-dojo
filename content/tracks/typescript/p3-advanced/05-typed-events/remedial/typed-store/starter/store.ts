// A store that tells its watchers what changed. The signatures are too loose.

export type Watcher<V> = (value: V, previous: V) => void;

/** todo: { onNameChange?: (value: string) => void; ... } */
export type Watchers<State> = unknown;

export class TypedStore<State extends object> {
  constructor(initial: State) {
    throw new Error("todo: write the constructor");
  }

  /** The current value of a property. */
  get(key: string): unknown {
    throw new Error("todo: write get()");
  }

  /** Changes a property and tells its watchers. */
  set(key: string, value: unknown): void {
    throw new Error("todo: write set()");
  }

  /** Calls watcher after each change of the property; returns a function that stops it. */
  watch(key: string, watcher: (value: any, previous: any) => void): () => void {
    throw new Error("todo: write watch()");
  }
}
