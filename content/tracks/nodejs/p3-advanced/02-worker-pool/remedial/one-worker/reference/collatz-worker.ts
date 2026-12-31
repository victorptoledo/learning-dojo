import { parentPort, workerData } from "node:worker_threads";

export interface Longest {
  start: number;
  steps: number;
}

export function longest(below: number): Longest {
  if (below < 2) throw new RangeError("below must be at least 2");
  let best: Longest = { start: 1, steps: 0 };
  for (let start = 2; start < below; start += 1) {
    let steps = 0;
    for (let n = start; n !== 1; steps += 1) n = n % 2 === 0 ? n / 2 : 3 * n + 1;
    if (steps > best.steps) best = { start, steps };
  }
  return best;
}

parentPort?.postMessage(longest((workerData as { below: number }).below));
