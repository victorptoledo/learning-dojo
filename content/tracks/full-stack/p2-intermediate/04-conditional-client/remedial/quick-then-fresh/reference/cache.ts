export interface QueryState<T> {
  data: T | undefined;
  error: unknown;
  loading: boolean;
}

interface Entry<T> extends QueryState<T> {
  /** Until this time nobody loads again. */
  freshUntil: number;
  invalidated: boolean;
  listeners: Set<() => void>;
}

export class QueryCache<T> {
  readonly #load: (key: string) => Promise<T>;
  readonly #freshMs: number;
  readonly #now: () => number;
  readonly #entries = new Map<string, Entry<T>>();

  constructor(load: (key: string) => Promise<T>, freshMs: number, now: () => number = Date.now) {
    this.#load = load;
    this.#freshMs = freshMs;
    this.#now = now;
  }

  #entry(key: string): Entry<T> {
    let entry = this.#entries.get(key);
    if (entry === undefined) {
      entry = { data: undefined, error: undefined, loading: false, freshUntil: -Infinity, invalidated: false, listeners: new Set() };
      this.#entries.set(key, entry);
    }
    return entry;
  }

  get(key: string): QueryState<T> {
    const entry = this.#entry(key);
    if (!entry.loading && this.#now() >= entry.freshUntil) {
      void this.#refresh(key, entry);
    }
    return { data: entry.data, error: entry.error, loading: entry.loading };
  }

  async #refresh(key: string, entry: Entry<T>): Promise<void> {
    entry.loading = true;
    entry.invalidated = false;
    this.#tell(entry);
    try {
      entry.data = await this.#load(key);
      entry.error = undefined;
    } catch (error) {
      entry.error = error;
    }
    entry.loading = false;
    entry.freshUntil = entry.invalidated ? -Infinity : this.#now() + this.#freshMs;
    this.#tell(entry);
    this.#loadForListeners(key, entry);
  }

  #tell(entry: Entry<T>): void {
    for (const listener of [...entry.listeners]) {
      listener();
    }
  }

  #loadForListeners(key: string, entry: Entry<T>): void {
    if (entry.invalidated && !entry.loading && entry.listeners.size > 0) {
      void this.#refresh(key, entry);
    }
  }

  subscribe(key: string, listener: () => void): () => void {
    const { listeners } = this.#entry(key);
    const own = () => listener();
    listeners.add(own);
    return () => void listeners.delete(own);
  }

  invalidate(key: string): void {
    const entry = this.#entry(key);
    entry.freshUntil = -Infinity;
    entry.invalidated = true;
    this.#loadForListeners(key, entry);
  }
}
