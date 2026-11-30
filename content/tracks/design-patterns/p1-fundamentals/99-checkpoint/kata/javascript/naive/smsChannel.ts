import type { Channel } from "./channel.ts";
import type { LegacySmsGateway } from "./legacySmsGateway.ts";
import { DeliveryError, type Message } from "./messages.ts";

const MAX_BODY = 160;

/** Adapter: hides the operator library's digits-only numbers, 160-character limit and booleans. */
export class SmsChannel implements Channel {
  private readonly operator: LegacySmsGateway;

  constructor(operator: LegacySmsGateway) {
    this.operator = operator;
  }

  deliver(message: Message): void {
    const digits = message.to.replaceAll("+", "").replaceAll(" ", "");
    const body = message.text.length > MAX_BODY ? `${message.text.slice(0, MAX_BODY - 3)}...` : message.text;
    if (!this.operator.sendSms(digits, body)) {
      throw new DeliveryError(`sms to ${message.to} failed`);
    }
  }
}
