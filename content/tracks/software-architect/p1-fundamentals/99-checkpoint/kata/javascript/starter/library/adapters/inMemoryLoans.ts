import type { Loan } from "../domain/loan.ts";

/** Driven adapter: the open loans, in memory. */
export class InMemoryLoans {
  #loans: Loan[] = [];

  byMember(memberId: string): Loan[] {
    return this.#loans.filter((loan) => loan.memberId === memberId);
  }

  byIsbn(isbn: string): Loan | undefined {
    return this.#loans.find((loan) => loan.isbn === isbn);
  }

  add(loan: Loan): void {
    this.#loans.push(loan);
  }

  remove(isbn: string): void {
    this.#loans = this.#loans.filter((loan) => loan.isbn !== isbn);
  }
}

export const inMemoryLoans = new InMemoryLoans();
