import type { Channel } from "./channel.ts";
import type { Mailer } from "./legacySmsGateway.ts";
import type { Message } from "./messages.ts";

/** Adapter: the first line of the text is the subject, the rest is the body. */
export class EmailChannel implements Channel {
  private readonly mailer: Mailer;

  constructor(mailer: Mailer) {
    this.mailer = mailer;
  }

  deliver(message: Message): void {
    const newline = message.text.indexOf("\n");
    const subject = newline < 0 ? message.text : message.text.slice(0, newline);
    const body = newline < 0 ? "" : message.text.slice(newline + 1);
    this.mailer.send(message.to, subject, body);
  }
}
