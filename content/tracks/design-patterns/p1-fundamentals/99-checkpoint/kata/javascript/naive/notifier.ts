import type { Channel } from "./channel.ts";
import { EmailChannel } from "./emailChannel.ts";
import type { LegacySmsGateway, Mailer } from "./legacySmsGateway.ts";
import type { Clock, Message } from "./messages.ts";
import { SmsChannel } from "./smsChannel.ts";

/**
 * Naive: the channels are strategies now, but the hub kept the duplicate suppression for
 * itself instead of decorating the channels. The structure tests must catch it.
 */
export class Notifier {
  private readonly channelsByName: ReadonlyMap<string, Channel>;
  private readonly clock: Clock | undefined;
  private readonly lastSent = new Map<string, number>();

  constructor(channels: ReadonlyMap<string, Channel>, clock?: Clock) {
    this.channelsByName = new Map(channels);
    this.clock = clock;
  }

  static standard(operator: LegacySmsGateway, mailer: Mailer, clock: Clock): Notifier {
    return new Notifier(new Map<string, Channel>([["sms", new SmsChannel(operator)], ["email", new EmailChannel(mailer)]]), clock);
  }

  send(message: Message): void {
    const channel = this.channelsByName.get(message.channel);
    if (channel === undefined) {
      throw new RangeError(`unknown channel: ${message.channel}`);
    }
    const key = JSON.stringify([message.channel, message.to, message.text]);
    const last = this.lastSent.get(key);
    if (this.clock !== undefined && last !== undefined && this.clock.now() - last < 10 * 60_000) {
      return;
    }
    channel.deliver(message);
    if (this.clock !== undefined) {
      this.lastSent.set(key, this.clock.now());
    }
  }

  channels(): string[] {
    return [...this.channelsByName.keys()].sort();
  }
}
