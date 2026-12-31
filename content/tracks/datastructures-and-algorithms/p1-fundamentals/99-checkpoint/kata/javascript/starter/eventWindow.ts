/** Answers questions about the events of the last windowMillis milliseconds in O(1). */
export class EventWindow {
  constructor(windowMillis: number) {
    throw new Error("todo event window");
  }

  /** Moves the clock to the timestamp and adds an event. */
  record(timestamp: number, user: string, latencyMs: number): void {
    throw new Error("todo record");
  }

  /** Moves the clock forward and drops the events that left the window. */
  advanceTo(now: number): void {
    throw new Error("todo advance to");
  }

  /** The clock. */
  get now(): number {
    throw new Error("todo now");
  }

  /** The events in the window. */
  get count(): number {
    throw new Error("todo count");
  }

  /** The users with at least one event in the window. */
  get distinctUsers(): number {
    throw new Error("todo distinct users");
  }

  /** The user's events in the window. */
  countFor(user: string): number {
    throw new Error("todo count for a user");
  }

  /** The largest latency in the window. */
  get maxLatency(): number | undefined {
    throw new Error("todo max latency");
  }

  /** The mean latency in the window. */
  get averageLatency(): number | undefined {
    throw new Error("todo average latency");
  }
}
