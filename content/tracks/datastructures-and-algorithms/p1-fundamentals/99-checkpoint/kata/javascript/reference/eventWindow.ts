interface Event {
  readonly timestamp: number;
  readonly user: string;
  readonly latency: number;
}

/** A queue that drops its first element in O(1), amortised. */
class Queue<T> {
  private items: T[] = [];
  private head = 0;

  get length(): number {
    return this.items.length - this.head;
  }

  get first(): T | undefined {
    return this.items[this.head];
  }

  get last(): T | undefined {
    return this.length > 0 ? this.items.at(-1) : undefined;
  }

  push(item: T): void {
    this.items.push(item);
  }

  dropFirst(): void {
    this.head++;
    if (this.head * 2 > this.items.length) {
      this.items = this.items.slice(this.head); // moves fewer items than it dropped
      this.head = 0;
    }
  }

  dropLast(): void {
    this.items.pop();
  }
}

/** Answers questions about the events of the last windowMillis milliseconds in O(1). */
export class EventWindow {
  private readonly windowMillis: number;
  private readonly events = new Queue<Event>();
  private readonly maxima = new Queue<Event>(); // decreasing latencies: the first is the maximum
  private readonly perUser = new Map<string, number>();
  private latencySum = 0;
  private clock = 0;

  constructor(windowMillis: number) {
    if (windowMillis < 1) {
      throw new RangeError("the window must be at least 1 ms");
    }
    this.windowMillis = windowMillis;
  }

  /** Moves the clock to the timestamp and adds an event. */
  record(timestamp: number, user: string, latencyMs: number): void {
    if (user.trim() === "") {
      throw new RangeError("a user is required");
    }
    if (latencyMs < 0) {
      throw new RangeError("a latency cannot be negative");
    }
    this.advanceTo(timestamp);
    const event: Event = { timestamp, user, latency: latencyMs };
    this.events.push(event);
    this.perUser.set(user, this.countFor(user) + 1);
    this.latencySum += latencyMs;
    while (this.maxima.last && this.maxima.last.latency < latencyMs) {
      this.maxima.dropLast(); // smaller and older: it can never be the maximum again
    }
    this.maxima.push(event);
  }

  /** Moves the clock forward and drops the events that left the window. */
  advanceTo(now: number): void {
    if (now < this.clock) {
      throw new RangeError(`time cannot go back from ${this.clock} to ${now}`);
    }
    this.clock = now;
    for (let gone = this.events.first; gone && gone.timestamp <= now - this.windowMillis; gone = this.events.first) {
      this.events.dropFirst();
      this.latencySum -= gone.latency;
      const left = this.countFor(gone.user) - 1;
      if (left > 0) {
        this.perUser.set(gone.user, left);
      } else {
        this.perUser.delete(gone.user);
      }
      if (this.maxima.first === gone) {
        this.maxima.dropFirst();
      }
    }
  }

  /** The clock. */
  get now(): number {
    return this.clock;
  }

  /** The events in the window. */
  get count(): number {
    return this.events.length;
  }

  /** The users with at least one event in the window. */
  get distinctUsers(): number {
    return this.perUser.size;
  }

  /** The user's events in the window. */
  countFor(user: string): number {
    return this.perUser.get(user) ?? 0;
  }

  /** The largest latency in the window. */
  get maxLatency(): number | undefined {
    return this.maxima.first?.latency;
  }

  /** The mean latency in the window. */
  get averageLatency(): number | undefined {
    return this.count > 0 ? this.latencySum / this.count : undefined;
  }
}
