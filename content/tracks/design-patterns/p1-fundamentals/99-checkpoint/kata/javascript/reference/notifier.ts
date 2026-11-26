import type { Channel } from "./channel.ts";
import { DeduplicatingChannel } from "./deduplicatingChannel.ts";
import { EmailChannel } from "./emailChannel.ts";
import type { LegacySmsGateway, Mailer } from "./legacySmsGateway.ts";
import type { Clock, Message } from "./messages.ts";
import { SmsChannel } from "./smsChannel.ts";

/** Routes each message to the channel named in it. Channels arrive from outside. */
export class Notifier {
  private readonly channelsByName: ReadonlyMap<string, Channel>;

  constructor(channels: ReadonlyMap<string, Channel>) {
    this.channelsByName = new Map(channels);
  }

  /** The production wiring: SMS and email, each suppressing duplicates for ten minutes. */
  static standard(operator: LegacySmsGateway, mailer: Mailer, clock: Clock): Notifier {
    const windowMs = 10 * 60_000;
    return new Notifier(new Map<string, Channel>([
      ["sms", new DeduplicatingChannel(new SmsChannel(operator), clock, windowMs)],
      ["email", new DeduplicatingChannel(new EmailChannel(mailer), clock, windowMs)],
    ]));
  }

  send(message: Message): void {
    const channel = this.channelsByName.get(message.channel);
    if (channel === undefined) {
      throw new RangeError(`unknown channel: ${message.channel}`);
    }
    channel.deliver(message);
  }

  channels(): string[] {
    return [...this.channelsByName.keys()].sort();
  }
}
