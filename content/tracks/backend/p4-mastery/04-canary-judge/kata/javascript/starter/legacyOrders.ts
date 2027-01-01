import type { Order } from "./models.ts";

/** A record of the legacy system: its fields by name. */
export type LegacyRecord = Readonly<Record<string, string | undefined>>;

/** The legacy record as an `Order`. The legacy codes, padding and number formats stop here. */
export function translateOrder(record: LegacyRecord): Order {
  throw new Error(`todo translate each field of ${record}, and name the one that is wrong`);
}
