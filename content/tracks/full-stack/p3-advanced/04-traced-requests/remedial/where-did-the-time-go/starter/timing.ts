export interface Timed<T> {
  result: T;
  header: string;
}

export async function withTimings<T>(work: () => Promise<T>, now: () => number = () => performance.now()): Promise<Timed<T>> {
  throw new Error("todo withTimings");
}

export function measure<T>(name: string, work: () => T): T {
  throw new Error("todo measure");
}
