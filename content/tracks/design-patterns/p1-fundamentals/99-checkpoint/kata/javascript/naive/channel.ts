import type { Message } from "./messages.ts";

/** One way of reaching people: the strategy the notifier picks by name. */
export interface Channel {
  /** Delivers the message or throws a DeliveryError. */
  deliver(message: Message): void;
}
