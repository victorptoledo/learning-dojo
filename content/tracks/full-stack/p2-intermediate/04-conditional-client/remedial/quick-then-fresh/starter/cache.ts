export interface QueryState<T> {
  data: T | undefined;
  error: unknown;
  loading: boolean;
}

export class QueryCache<T> {
  constructor(load: (key: string) => Promise<T>, freshMs: number, now: () => number = Date.now) {
    // todo
  }

  get(key: string): QueryState<T> {
    throw new Error("todo get");
  }

  subscribe(key: string, listener: () => void): () => void {
    throw new Error("todo subscribe");
  }

  invalidate(key: string): void {
    throw new Error("todo invalidate");
  }
}
