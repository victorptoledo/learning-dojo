/** A notification: the channel to use ("sms", "email" ...), the recipient and the text. */
export interface Message {
  readonly channel: string;
  readonly to: string;
  readonly text: string;
}

/** A channel could not deliver a message. */
export class DeliveryError extends Error {
  override name = "DeliveryError";
}

/** The current instant, in milliseconds since the epoch. `Date` is the system clock. */
export interface Clock {
  now(): number;
}
