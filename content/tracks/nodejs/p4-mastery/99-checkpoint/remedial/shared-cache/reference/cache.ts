export interface CacheOptions {
  ttlMs: number;
  maxEntries: number;
  now?: () => number;
}

export interface Cache<T> {
  get(key: string): Promise<T>;
}

export function createCache<T>(load: (key: string) => Promise<T>, options: CacheOptions): Cache<T> {
  const { ttlMs, maxEntries, now = Date.now } = options;
  const values = new Map<string, { value: T; arrived: number }>();
  const running = new Map<string, Promise<T>>();

  async function fetchValue(key: string): Promise<T> {
    try {
      const value = await load(key);
      values.delete(key);
      values.set(key, { value, arrived: now() });
      for (const oldest of values.keys()) {
        if (values.size <= maxEntries) break;
        values.delete(oldest);
      }
      return value;
    } finally {
      running.delete(key);
    }
  }

  return {
    async get(key) {
      const found = values.get(key);
      if (found && now() - found.arrived < ttlMs) return found.value;
      let call = running.get(key);
      if (!call) {
        call = fetchValue(key);
        running.set(key, call);
      }
      return call;
    },
  };
}
