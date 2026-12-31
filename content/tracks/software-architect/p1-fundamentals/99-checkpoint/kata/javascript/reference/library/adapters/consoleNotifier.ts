import type { Notifier } from "../domain/ports.ts";

/** Driven adapter: messages to members, on the console. */
export class ConsoleNotifier implements Notifier {
  send(memberId: string, message: string): void {
    console.log(`to ${memberId}: ${message}`);
  }
}
