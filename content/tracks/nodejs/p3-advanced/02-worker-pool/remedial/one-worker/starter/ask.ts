import type { Longest } from "./collatz-worker.ts";

export const WORKER_FILE = new URL("./collatz-worker.ts", import.meta.url);

export function longestInWorker(below: number, timeoutMs = 10_000, file: URL = WORKER_FILE): Promise<Longest> {
  throw new Error("todo: write longestInWorker()");
}
