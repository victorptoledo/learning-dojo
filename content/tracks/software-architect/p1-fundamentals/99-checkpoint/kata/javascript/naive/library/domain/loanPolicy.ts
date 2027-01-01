import { type IsoDate, addDays } from "./dates.ts";
import { type Loan, LoanRefusedError, isOverdue } from "./loan.ts";

const MAX_LOANS = 3;
const LOAN_DAYS = 14;

/** Who may borrow, and for how long. Pure: everything it needs comes in as arguments. */
export class LoanPolicy {
  checkCanBorrow(current: readonly Loan[], today: IsoDate): void {
    if (current.some((loan) => isOverdue(loan, today))) throw new LoanRefusedError("member has an overdue loan");
    if (current.length >= MAX_LOANS) throw new LoanRefusedError(`member has ${MAX_LOANS} loans`);
  }

  dueDate(borrowedOn: IsoDate): IsoDate {
    return addDays(borrowedOn, LOAN_DAYS);
  }
}
