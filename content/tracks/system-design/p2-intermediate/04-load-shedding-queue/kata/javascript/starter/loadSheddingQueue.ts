import type { Priority, QueueStats } from "./queueTypes.ts";

/** A bounded work queue that sheds low-priority work and drops jobs past their deadline. */
export class LoadSheddingQueue {
  constructor(capacity: number, sheddableLimit: number, maxWaitMs: number, now: () => number) {
    throw new Error("todo queue");
  }

  /** True if the job was queued. */
  offer(job: string, priority: Priority): boolean {
    throw new Error("todo offer");
  }

  /** The next live job: critical first, oldest first. */
  poll(): string | undefined {
    throw new Error("todo poll");
  }

  /** Live jobs queued. */
  size(): number {
    throw new Error("todo size");
  }

  stats(): QueueStats {
    throw new Error("todo stats");
  }
}
