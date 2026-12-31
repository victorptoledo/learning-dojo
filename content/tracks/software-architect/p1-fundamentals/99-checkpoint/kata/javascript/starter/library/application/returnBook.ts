import { inMemoryLoans } from "../adapters/inMemoryLoans.ts";
import { consoleNotifier } from "../adapters/consoleNotifier.ts";
import { lateFeeCents } from "../domain/loan.ts";

/** The use case: a book comes back, maybe late. */
export class ReturnBook {
  giveBack(isbn: string): number {
    const loan = inMemoryLoans.byIsbn(isbn);
    if (!loan) throw new RangeError(`not on loan: ${isbn}`);
    inMemoryLoans.remove(isbn);
    const fee = lateFeeCents(loan, new Date().toISOString().slice(0, 10));
    if (fee > 0) consoleNotifier.send(loan.memberId, `Late fee: ${fee} cents`);
    return fee;
  }
}
