/** One posted line. Do not change it. */
export interface LedgerEntry {
  readonly id: string;
  readonly customerId: string;
  readonly reference: string;
  readonly amountCents: number;
}

/** Billing's book of charges. Do not change it. */
export class Ledger {
  readonly #entries: LedgerEntry[] = [];

  post(customerId: string, reference: string, amountCents: number): string {
    const id = `CH-${this.#entries.length + 1}`;
    this.#entries.push({ id, customerId, reference, amountCents });
    return id;
  }

  entries(): LedgerEntry[] {
    return [...this.#entries];
  }
}
