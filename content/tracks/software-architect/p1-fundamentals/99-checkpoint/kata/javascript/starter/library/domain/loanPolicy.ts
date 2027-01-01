import { inMemoryLoans } from "../adapters/inMemoryLoans.ts";
import { type IsoDate, addDays } from "./dates.ts";
import { LoanRefusedError, isOverdue } from "./loan.ts";

const MAX_LOANS = 3;
const LOAN_DAYS = 14;

/** Who may borrow, and for how long. */
export class LoanPolicy {
  checkCanBorrow(memberId: string): void {
    const current = inMemoryLoans.byMember(memberId);
    const today = new Date().toISOString().slice(0, 10);
    if (current.some((loan) => isOverdue(loan, today))) throw new LoanRefusedError("member has an overdue loan");
    if (current.length >= MAX_LOANS) throw new LoanRefusedError(`member has ${MAX_LOANS} loans`);
  }

  dueDate(): IsoDate {
    return addDays(new Date().toISOString().slice(0, 10), LOAN_DAYS);
  }
}
