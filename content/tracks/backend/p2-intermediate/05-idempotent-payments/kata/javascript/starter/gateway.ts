import { setTimeout as sleep } from "node:timers/promises";
import { Declined } from "./payments.ts";

/** The card processor. Every charge moves real money. Written for you. */
export interface PaymentGateway {
  /** Charges the account and gives the charge id, or rejects with `Declined`. */
  charge(account: string, amountCents: number): Promise<string>;
}

/** Counts charges, declines amounts that end in 13, and is slow. */
export class FakeGateway implements PaymentGateway {
  charges = 0;

  async charge(account: string, amountCents: number): Promise<string> {
    await sleep(50);
    this.charges++;
    if (amountCents % 100 === 13) throw new Declined(`card declined for ${account}`);
    return `ch_${this.charges}`;
  }
}
