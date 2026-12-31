import type { ChargeReceipt, ChargeRequest } from "./charges.ts";

/** What billing publishes for other contexts. */
export interface Billing {
  charge(request: ChargeRequest): ChargeReceipt;
  charges(): ChargeReceipt[];
}
