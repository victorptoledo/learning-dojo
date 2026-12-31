import { type IsoDate, daysBetween } from "./dates.ts";

export interface Book {
  readonly isbn: string;
  readonly title: string;
}

/** A book lent to a member. Do not change it. */
export interface Loan {
  readonly isbn: string;
  readonly memberId: string;
  readonly borrowedOn: IsoDate;
  readonly dueOn: IsoDate;
}

export function isOverdue(loan: Loan, today: IsoDate): boolean {
  return today > loan.dueOn;
}

/** 25 cents per day after the due date, at most 1000. */
export function lateFeeCents(loan: Loan, returnedOn: IsoDate): number {
  return Math.min(1000, Math.max(0, daysBetween(loan.dueOn, returnedOn)) * 25);
}

/** A loan the library's rules do not allow. */
export class LoanRefusedError extends Error {
  override readonly name = "LoanRefusedError";
}
