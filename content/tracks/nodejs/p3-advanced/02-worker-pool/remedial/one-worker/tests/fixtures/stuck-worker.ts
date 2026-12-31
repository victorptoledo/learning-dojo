// Never answers.
import { workerData } from "node:worker_threads";

const flag = new Int32Array((workerData as { below: SharedArrayBuffer }).below);
for (;;) Atomics.add(flag, 0, 1);
