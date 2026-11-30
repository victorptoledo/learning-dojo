import type { Channel } from "./channel.ts";
import type { Clock, Message } from "./messages.ts";

/**
 * Decorator: drops a message equal to one delivered less than `windowMs` ago. Only
 * successful deliveries count, so a failed send can be retried at once.
 */
export class DeduplicatingChannel implements Channel {
  private readonly inner: Channel;
  private readonly clock: Clock;
  private readonly windowMs: number;
  private readonly lastDelivered = new Map<string, number>();

  constructor(inner: Channel, clock: Clock, windowMs: number) {
    if (windowMs <= 0) {
      throw new RangeError("window must be positive");
    }
    this.inner = inner;
    this.clock = clock;
    this.windowMs = windowMs;
  }

  deliver(message: Message): void {
    // Messages are equal by value: the key holds every field.
    const key = JSON.stringify([message.channel, message.to, message.text]);
    const now = this.clock.now();
    const last = this.lastDelivered.get(key);
    if (last !== undefined && now - last < this.windowMs) {
      return;
    }
    this.inner.deliver(message);
    this.lastDelivered.set(key, now);
  }
}
