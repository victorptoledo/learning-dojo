import type { Priority, QueueStats } from "./queueTypes.ts";

interface Job {
  readonly id: string;
  readonly offeredAt: number;
}

/** A bounded work queue that sheds low-priority work and drops jobs past their deadline. */
export class LoadSheddingQueue {
  private readonly capacity: number;
  private readonly sheddableLimit: number;
  private readonly maxWaitMs: number;
  private readonly now: () => number;
  private readonly critical: Job[] = [];
  private readonly sheddable: Job[] = [];
  private readonly counts = { accepted: 0, rejected: 0, shed: 0, expired: 0, served: 0 };

  constructor(capacity: number, sheddableLimit: number, maxWaitMs: number, now: () => number) {
    if (capacity < 1 || sheddableLimit < 0 || sheddableLimit > capacity) {
      throw new RangeError("need capacity >= 1 and 0 <= sheddableLimit <= capacity");
    }
    if (!(maxWaitMs > 0)) {
      throw new RangeError("maxWaitMs must be positive");
    }
    this.capacity = capacity;
    this.sheddableLimit = sheddableLimit;
    this.maxWaitMs = maxWaitMs;
    this.now = now;
  }

  /** True if the job was queued. */
  offer(job: string, priority: Priority): boolean {
    this.dropExpired();
    let queued = this.critical.length + this.sheddable.length;
    if (priority === "critical" && queued >= this.capacity && this.sheddable.pop() !== undefined) {
      this.counts.shed++; // the newest sheddable job made room
      queued--;
    }
    if (queued >= (priority === "critical" ? this.capacity : this.sheddableLimit)) {
      this.counts.rejected++;
      return false;
    }
    this[priority].push({ id: job, offeredAt: this.now() });
    this.counts.accepted++;
    return true;
  }

  /** The next live job: critical first, oldest first. */
  poll(): string | undefined {
    this.dropExpired();
    const next = this.critical.shift() ?? this.sheddable.shift();
    if (next !== undefined) {
      this.counts.served++;
    }
    return next?.id;
  }

  /** Live jobs queued. */
  size(): number {
    this.dropExpired();
    return this.critical.length + this.sheddable.length;
  }

  stats(): QueueStats {
    return { ...this.counts };
  }

  private dropExpired(): void {
    const now = this.now();
    for (const queue of [this.critical, this.sheddable]) {
      while (queue[0] !== undefined && now - queue[0].offeredAt >= this.maxWaitMs) {
        queue.shift();
        this.counts.expired++;
      }
    }
  }
}
