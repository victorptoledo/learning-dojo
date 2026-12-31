import { AsyncLocalStorage } from "node:async_hooks";

export interface Timed<T> {
  result: T;
  header: string;
}

interface Entry {
  total: number;
  calls: number;
}

interface Timings {
  now: () => number;
  entries: Map<string, Entry>;
}

const storage = new AsyncLocalStorage<Timings>();

function headerOf(entries: Map<string, Entry>): string {
  return [...entries]
    .filter(([, { calls }]) => calls > 0)
    .map(([name, { total, calls }]) => `${name};dur=${Math.round(total * 10) / 10}${calls > 1 ? `;desc="${calls} calls"` : ""}`)
    .join(", ");
}

export async function withTimings<T>(work: () => Promise<T>, now: () => number = () => performance.now()): Promise<Timed<T>> {
  const entries = new Map<string, Entry>();
  const result = await storage.run({ now, entries }, work);
  return { result, header: headerOf(entries) };
}

export function measure<T>(name: string, work: () => T): T {
  if (!/^[\w-]+$/.test(name)) {
    throw new RangeError(`bad name: ${name}`);
  }
  const timings = storage.getStore();
  if (timings === undefined) {
    return work();
  }
  const { now, entries } = timings;
  const entry = entries.get(name) ?? { total: 0, calls: 0 };
  entries.set(name, entry);
  const start = now();
  const stop = () => {
    entry.total += now() - start;
    entry.calls++;
  };

  let result: T;
  try {
    result = work();
  } catch (error) {
    stop();
    throw error;
  }
  if (result instanceof Promise) {
    return result.finally(stop) as T;
  }
  stop();
  return result;
}
