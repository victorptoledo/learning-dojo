import type { Today } from "../domain/dates.ts";
import { lateFeeCents } from "../domain/loan.ts";
import type { Loans, Notifier } from "../domain/ports.ts";

/** The use case: a book comes back, maybe late. */
export class ReturnBook {
  readonly #loans: Loans;
  readonly #notifier: Notifier;
  readonly #today: Today;

  constructor(loans: Loans, notifier: Notifier, today: Today = () => new Date().toISOString().slice(0, 10)) {
    this.#loans = loans;
    this.#notifier = notifier;
    this.#today = today;
  }

  giveBack(isbn: string): number {
    const loan = this.#loans.byIsbn(isbn);
    if (!loan) throw new RangeError(`not on loan: ${isbn}`);
    this.#loans.remove(isbn);
    const fee = lateFeeCents(loan, this.#today());
    if (fee > 0) this.#notifier.send(loan.memberId, `Late fee: ${fee} cents`);
    return fee;
  }
}
