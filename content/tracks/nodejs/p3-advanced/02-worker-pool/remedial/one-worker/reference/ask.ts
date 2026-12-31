import { Worker } from "node:worker_threads";
import type { Longest } from "./collatz-worker.ts";

export const WORKER_FILE = new URL("./collatz-worker.ts", import.meta.url);

export function longestInWorker(below: number, timeoutMs = 10_000, file: URL = WORKER_FILE): Promise<Longest> {
  const { promise, resolve, reject } = Promise.withResolvers<Longest>();
  const worker = new Worker(file, { workerData: { below } });
  const timer = setTimeout(() => {
    reject(new Error(`timed out after ${timeoutMs} ms`));
    void worker.terminate();
  }, timeoutMs);
  worker.once("message", resolve);
  worker.once("error", reject);
  worker.once("exit", (code) => {
    clearTimeout(timer);
    reject(new Error(`worker exited with code ${code}`));
  });
  return promise;
}
