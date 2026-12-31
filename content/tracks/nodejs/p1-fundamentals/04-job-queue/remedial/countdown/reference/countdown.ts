import { EventEmitter } from "node:events";

export interface CountdownEvents {
  tick: [left: number];
  done: [];
  stopped: [left: number];
}

export class Countdown extends EventEmitter<CountdownEvents> {
  #left: number;
  #stepMs: number;
  #state: "new" | "running" | "over" = "new";
  #timer: NodeJS.Timeout | undefined;

  constructor(from: number, stepMs = 1000) {
    super();
    if (!Number.isInteger(from) || from < 1) throw new RangeError("from must be a whole number of at least 1");
    this.#left = from;
    this.#stepMs = stepMs;
  }

  start(): this {
    if (this.#state !== "new") throw new Error("already started");
    this.#state = "running";
    queueMicrotask(() => this.#step());
    return this;
  }

  #step(): void {
    if (this.#state !== "running") return;
    if (this.#left === 0) {
      this.#state = "over";
      this.emit("done");
      return;
    }
    this.#timer = setTimeout(() => {
      this.#left -= 1;
      this.#step();
    }, this.#stepMs);
    this.emit("tick", this.#left);
  }

  stop(): void {
    if (this.#state !== "running") return;
    this.#state = "over";
    clearTimeout(this.#timer);
    this.emit("stopped", this.#left);
  }
}

export function finished(countdown: Countdown): Promise<"done" | "stopped"> {
  return new Promise((resolve) => {
    const onDone = () => {
      countdown.off("stopped", onStopped);
      resolve("done");
    };
    const onStopped = () => {
      countdown.off("done", onDone);
      resolve("stopped");
    };
    countdown.once("done", onDone);
    countdown.once("stopped", onStopped);
  });
}
