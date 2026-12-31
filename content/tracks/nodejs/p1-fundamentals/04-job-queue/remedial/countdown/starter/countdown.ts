import { EventEmitter } from "node:events";

export interface CountdownEvents {
  tick: [left: number];
  done: [];
  stopped: [left: number];
}

export class Countdown extends EventEmitter<CountdownEvents> {
  constructor(from: number, stepMs = 1000) {
    super();
    throw new Error("todo: check and keep the arguments");
  }

  start(): this {
    throw new Error("todo: write start()");
  }

  stop(): void {
    throw new Error("todo: write stop()");
  }
}

export function finished(countdown: Countdown): Promise<"done" | "stopped"> {
  throw new Error("todo: write finished()");
}
