// The overdue report, on its own: it only reads loans.
import type { Loan } from "./records.ts";

const compare = (a: string, b: string): number => (a < b ? -1 : a > b ? 1 : 0);
const byMemberThenIsbn = (a: Loan, b: Loan): number => compare(a.member.id, b.member.id) || compare(a.book.isbn, b.book.isbn);

export function renderOverdue(loans: Iterable<Loan>, today: string): string {
  const late = [...loans].filter((loan) => loan.daysLate(today) > 0).sort(byMemberThenIsbn);
  if (late.length === 0) {
    return "Nothing overdue";
  }
  const lines = late.map((loan) => `${loan.member.id} ${loan.book.title} (${loan.daysLate(today)} days)`);
  return `Overdue on ${today}:\n- ${lines.join("\n- ")}`;
}
