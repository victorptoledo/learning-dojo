// Works, but keeps the held messages and their channels in two parallel lists.
import { type Channel, parseChannel } from "./channel.ts";

const QUIET_FROM = 22;
const QUIET_UNTIL = 7;

const isQuiet = (hour: number): boolean => hour >= QUIET_FROM || hour < QUIET_UNTIL;

function checkHour(hour: number): void {
  if (hour < 0 || hour > 23) throw new RangeError("hour must be 0-23");
}

export class Dispatcher {
  private readonly sentMessages: string[] = [];
  private readonly heldMessages: string[] = [];
  private readonly heldChannels: Channel[] = [];
  private cost = 0;

  /** Sends now, or holds an SMS or push during quiet hours. Returns whether it was sent. */
  send(channelName: string, user: string, text: string | null | undefined, hour: number): boolean {
    const channel = parseChannel(channelName);
    if (text === null || text === undefined || text.trim().length === 0) throw new RangeError("text is required");
    checkHour(hour);
    const message = channel.format(user, text);
    if (channel.waitsForQuietHours() && isQuiet(hour)) {
      this.heldMessages.push(message);
      this.heldChannels.push(channel);
      return false;
    }
    this.deliver(channel, message);
    return true;
  }

  /** Outside quiet hours, sends everything held, in order. Returns how many were sent. */
  releaseHeld(hour: number): number {
    checkHour(hour);
    if (isQuiet(hour)) return 0;
    const channels = this.heldChannels.splice(0);
    const released = this.heldMessages.splice(0);
    released.forEach((message, i) => {
      const channel = channels[i];
      if (channel !== undefined) this.deliver(channel, message);
    });
    return released.length;
  }

  sent(): string[] {
    return [...this.sentMessages];
  }

  held(): string[] {
    return [...this.heldMessages];
  }

  costCents(): number {
    return this.cost;
  }

  private deliver(channel: Channel, message: string): void {
    this.sentMessages.push(message);
    this.cost += channel.costCents();
  }
}
