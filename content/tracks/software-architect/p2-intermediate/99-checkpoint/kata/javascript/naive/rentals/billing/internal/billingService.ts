import type { Billing } from "../api/billing.ts";
import type { ChargeReceipt, ChargeRequest } from "../api/charges.ts";
import { Ledger } from "./ledger.ts";

/** Provides billing's api over its own ledger. */
export class BillingService implements Billing {
  readonly #ledger = new Ledger();

  charge(request: ChargeRequest): ChargeReceipt {
    const chargeId = this.#ledger.post(request.customerId, request.reference, request.amountCents);
    return { chargeId, ...request };
  }

  charges(): ChargeReceipt[] {
    return this.#ledger.entries().map(({ id, ...entry }) => ({ chargeId: id, ...entry }));
  }
}
