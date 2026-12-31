import { inMemoryLoans } from "../adapters/inMemoryLoans.ts";
import { consoleNotifier } from "../adapters/consoleNotifier.ts";
import { InMemoryBooks } from "../adapters/inMemoryBooks.ts";
import { type Loan, LoanRefusedError } from "../domain/loan.ts";
import { LoanPolicy } from "../domain/loanPolicy.ts";

/** The use case: a member borrows a book. */
export class BorrowBook {
  readonly #books: InMemoryBooks;
  readonly #policy = new LoanPolicy();

  constructor(books: InMemoryBooks) {
    this.#books = books;
  }

  borrow(memberId: string, isbn: string): Loan {
    if (!this.#books.find(isbn)) throw new RangeError(`unknown book ${isbn}`);
    if (inMemoryLoans.byIsbn(isbn)) throw new LoanRefusedError(`already on loan: ${isbn}`);
    this.#policy.checkCanBorrow(memberId);
    const borrowedOn = new Date().toISOString().slice(0, 10);
    const loan: Loan = { isbn, memberId, borrowedOn, dueOn: this.#policy.dueDate() };
    inMemoryLoans.add(loan);
    console.log(`loan of ${isbn} to ${memberId}`);
    consoleNotifier.send(memberId, `Due back on ${loan.dueOn}`);
    return loan;
  }
}
