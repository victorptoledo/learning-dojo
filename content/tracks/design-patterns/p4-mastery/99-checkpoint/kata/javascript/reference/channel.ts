// A way to reach a user. The type code became a closed union: each channel owns its format,
// its price and whether it waits for quiet hours, and the compiler knows all three.

interface ChannelRules {
  format(user: string, text: string): string;
  costCents(): number;
  waitsForQuietHours(): boolean;
}

export class Email implements ChannelRules {
  format(user: string, text: string): string {
    return `EMAIL ${user}: ${text}`;
  }

  costCents(): number {
    return 0;
  }

  waitsForQuietHours(): boolean {
    return false;
  }
}

export class Sms implements ChannelRules {
  static readonly MAX_LENGTH = 160;

  format(user: string, text: string): string {
    const body = text.length <= Sms.MAX_LENGTH ? text : `${text.slice(0, Sms.MAX_LENGTH - 3)}...`;
    return `SMS ${user}: ${body}`;
  }

  costCents(): number {
    return 5;
  }

  waitsForQuietHours(): boolean {
    return true;
  }
}

export class Push implements ChannelRules {
  static readonly TITLE_LENGTH = 40;

  format(user: string, text: string): string {
    return `PUSH ${user}: ${text.slice(0, Push.TITLE_LENGTH)}`;
  }

  costCents(): number {
    return 1;
  }

  waitsForQuietHours(): boolean {
    return true;
  }
}

export type Channel = Email | Sms | Push;

const BY_NAME = new Map<string, () => Channel>([
  ["email", () => new Email()],
  ["sms", () => new Sms()],
  ["push", () => new Push()],
]);

export function parseChannel(name: string): Channel {
  const make = BY_NAME.get(name);
  if (make === undefined) throw new RangeError(`unknown channel: ${name}`);
  return make();
}
