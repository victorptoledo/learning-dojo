import type { LegacySmsGateway, Mailer } from "./legacySmsGateway.ts";
import { type Clock, DeliveryError, type Message } from "./messages.ts";

/**
 * Sends notifications. Every channel is a branch of one switch, the SMS library's quirks are
 * handled inline, and duplicate suppression is tangled with sending, so adding a channel or
 * turning suppression off for one of them means editing this method.
 */
export class Notifier {
  private readonly sms: LegacySmsGateway;
  private readonly mailer: Mailer;
  private readonly clock: Clock;
  private readonly lastSent = new Map<string, number>();

  constructor(sms: LegacySmsGateway, mailer: Mailer, clock: Clock) {
    this.sms = sms;
    this.mailer = mailer;
    this.clock = clock;
  }

  send(message: Message): void {
    const key = `${message.channel}|${message.to}|${message.text}`;
    const now = this.clock.now();
    const last = this.lastSent.get(key);
    if (last !== undefined && now - last < 10 * 60_000) {
      return;
    }
    switch (message.channel) {
      case "sms": {
        const digits = message.to.replaceAll("+", "").replaceAll(" ", "");
        let body = message.text;
        if (body.length > 160) {
          body = `${body.slice(0, 157)}...`;
        }
        if (!this.sms.sendSms(digits, body)) {
          throw new DeliveryError(`sms to ${message.to} failed`);
        }
        break;
      }
      case "email": {
        const newline = message.text.indexOf("\n");
        const subject = newline < 0 ? message.text : message.text.slice(0, newline);
        const body = newline < 0 ? "" : message.text.slice(newline + 1);
        this.mailer.send(message.to, subject, body);
        break;
      }
      default:
        throw new RangeError(`unknown channel: ${message.channel}`);
    }
    this.lastSent.set(key, now);
  }
}
