import type { Leg } from "../domain/leg.ts";

// The messages to and from the suppliers. Do not change them.

/** A command to one supplier: reserve or release the trip's leg. */
export interface SupplierCommand {
  readonly action: "reserve" | "release";
  readonly tripId: string;
  readonly leg: Leg;
}

/**
 * A supplier's answer to a reserve command, delivered at least once: the same message (same
 * `messageId`) can arrive twice. `detail` is the confirmation code when `reserved` is true, and
 * the reason otherwise.
 */
export interface SupplierReply {
  readonly messageId: string;
  readonly tripId: string;
  readonly leg: Leg;
  readonly reserved: boolean;
  readonly detail: string;
}

/** The channel to the suppliers. */
export type CommandBus = (command: SupplierCommand) => void;

/** Where replies that cannot be processed go, so a person can look at them. */
export type DeadLetterChannel = (reply: SupplierReply, reason: string) => void;
