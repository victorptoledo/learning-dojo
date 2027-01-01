import type { Book, Loan } from "./loan.ts";

/** Driven port: the catalogue. */
export interface Books {
  find(isbn: string): Book | undefined;
}

/** Driven port: the open loans. */
export interface Loans {
  byMember(memberId: string): Loan[];
  byIsbn(isbn: string): Loan | undefined;
  add(loan: Loan): void;
  remove(isbn: string): void;
}

/** Driven port: telling a member something. */
export interface Notifier {
  send(memberId: string, message: string): void;
}
