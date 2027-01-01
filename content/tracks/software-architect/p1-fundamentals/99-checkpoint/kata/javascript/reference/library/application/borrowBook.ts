import type { Today } from "../domain/dates.ts";
import { type Loan, LoanRefusedError } from "../domain/loan.ts";
import { LoanPolicy } from "../domain/loanPolicy.ts";
import type { Books, Loans, Notifier } from "../domain/ports.ts";

/** The use case: a member borrows a book. */
export class BorrowBook {
  readonly #books: Books;
  readonly #loans: Loans;
  readonly #notifier: Notifier;
  readonly #today: Today;
  readonly #policy = new LoanPolicy();

  constructor(books: Books, loans: Loans, notifier: Notifier, today: Today) {
    this.#books = books;
    this.#loans = loans;
    this.#notifier = notifier;
    this.#today = today;
  }

  borrow(memberId: string, isbn: string): Loan {
    if (!this.#books.find(isbn)) throw new RangeError(`unknown book ${isbn}`);
    if (this.#loans.byIsbn(isbn)) throw new LoanRefusedError(`already on loan: ${isbn}`);
    const borrowedOn = this.#today();
    this.#policy.checkCanBorrow(this.#loans.byMember(memberId), borrowedOn);
    const loan: Loan = { isbn, memberId, borrowedOn, dueOn: this.#policy.dueDate(borrowedOn) };
    this.#loans.add(loan);
    this.#notifier.send(memberId, `Due back on ${loan.dueOn}`);
    return loan;
  }
}
