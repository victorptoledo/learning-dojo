// A store that tells its watchers what changed.

export type Watcher<V> = (value: V, previous: V) => void;

export type Watchers<State> = {
  [K in keyof State as K extends string ? `on${Capitalize<K>}Change` : never]?: (
    value: State[K],
  ) => void;
};

export class TypedStore<State extends object> {
  readonly #state: State;
  readonly #watchers = new Map<keyof State, Set<{ call: Watcher<never> }>>();

  constructor(initial: State) {
    this.#state = { ...initial };
  }

  /** The current value of a property. */
  get<K extends keyof State>(key: K): State[K] {
    return this.#state[key];
  }

  /** Changes a property and tells its watchers. */
  set<K extends keyof State>(key: K, value: State[K]): void {
    const previous = this.#state[key];
    if (Object.is(previous, value)) {
      return;
    }
    this.#state[key] = value;
    // watch() only files a Watcher<State[K]> under K.
    for (const { call } of [...(this.#watchers.get(key) ?? [])]) {
      (call as Watcher<State[K]>)(value, previous);
    }
  }

  /** Calls watcher after each change of the property; returns a function that stops it. */
  watch<K extends keyof State>(key: K, watcher: Watcher<State[K]>): () => void {
    const watchers = this.#watchers.get(key) ?? new Set();
    this.#watchers.set(key, watchers);
    // A new object per registration: the same function may watch twice.
    const entry = { call: watcher };
    watchers.add(entry);
    return () => {
      watchers.delete(entry);
    };
  }
}
