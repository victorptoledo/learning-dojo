export interface CacheOptions {
  ttlMs: number;
  maxEntries: number;
  now?: () => number;
}

export interface Cache<T> {
  get(key: string): Promise<T>;
}

export function createCache<T>(load: (key: string) => Promise<T>, options: CacheOptions): Cache<T> {
  throw new Error("todo: write createCache()");
}
