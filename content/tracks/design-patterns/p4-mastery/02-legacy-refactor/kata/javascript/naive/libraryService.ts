// Half done: records and helpers, but the member type is still a string compared in here.
import { addDays } from "./dates.ts";
import { MemberType } from "./memberType.ts";
import { formatCents } from "./money.ts";
import { renderOverdue } from "./overdueReport.ts";
import { type Book, Loan, type Member } from "./records.ts";

const FINE_LIMIT_CENTS = 500;

function requireText(text: string | undefined, message: string): void {
  if (text === undefined || text.trim().length === 0) throw new RangeError(message);
}

function maxLoans(type: string): number {
  return type === "student" ? 3 : type === "staff" ? 10 : 1;
}

function loanDays(type: string): number {
  return type === "student" ? 14 : type === "staff" ? 28 : 7;
}

function lateFee(type: string, daysLate: number): number {
  return type === "student" ? Math.min(500, daysLate * 10) : type === "staff" ? 0 : daysLate * 50;
}

export class LibraryService {
  private readonly books = new Map<string, Book>();
  private readonly members = new Map<string, Member>();
  private readonly loans = new Map<string, Loan>();
  private readonly fineCents = new Map<string, number>();
  private readonly sent: string[] = [];

  addBook(isbn: string, title: string | undefined): void {
    requireText(isbn, "isbn is required");
    requireText(title, "title is required");
    if (this.books.has(isbn)) throw new RangeError(`book exists: ${isbn}`);
    this.books.set(isbn, { isbn, title: title ?? "" });
  }

  addMember(id: string, type: string): void {
    requireText(id, "member id is required");
    MemberType.parse(type);
    if (this.members.has(id)) throw new RangeError(`member exists: ${id}`);
    this.members.set(id, { id, type });
    this.fineCents.set(id, 0);
  }

  borrow(memberId: string, isbn: string, today: string): string {
    const member = this.member(memberId);
    const book = this.book(isbn);
    if (this.loans.has(isbn)) throw new Error(`already on loan: ${isbn}`);
    if (this.fines(memberId) > FINE_LIMIT_CENTS) throw new Error(`unpaid fines: ${memberId}`);
    if (this.loansOf(member) >= maxLoans(member.type)) throw new Error(`loan limit reached: ${memberId}`);
    const loan = new Loan(member, book, addDays(today, loanDays(member.type)));
    this.loans.set(isbn, loan);
    this.sent.push(`${memberId}: you borrowed "${book.title}", due ${loan.due}`);
    return loan.due;
  }

  giveBack(memberId: string, isbn: string, today: string): number {
    const loan = this.loans.get(isbn);
    if (loan === undefined || loan.member.id !== memberId) {
      throw new Error(`${memberId} has not borrowed ${isbn}`);
    }
    const daysLate = loan.daysLate(today);
    const fee = lateFee(loan.member.type, daysLate);
    this.loans.delete(isbn);
    this.fineCents.set(memberId, this.fines(memberId) + fee);
    if (fee > 0) {
      this.sent.push(`${memberId}: "${loan.book.title}" was ${daysLate} days late, fee ${formatCents(fee)}`);
    }
    return fee;
  }

  payFine(memberId: string, cents: number): void {
    const owed = this.fines(memberId);
    if (cents <= 0) throw new RangeError("payment must be positive");
    if (cents > owed) throw new RangeError(`payment exceeds fines: ${owed}`);
    this.fineCents.set(memberId, owed - cents);
  }

  fines(memberId: string): number {
    this.member(memberId);
    return this.fineCents.get(memberId) ?? 0;
  }

  overdueReport(today: string): string {
    return renderOverdue(this.loans.values(), today);
  }

  outbox(): string[] {
    return [...this.sent];
  }

  private member(id: string): Member {
    const member = this.members.get(id);
    if (member === undefined) throw new RangeError(`unknown member: ${id}`);
    return member;
  }

  private book(isbn: string): Book {
    const book = this.books.get(isbn);
    if (book === undefined) throw new RangeError(`unknown book: ${isbn}`);
    return book;
  }

  private loansOf(member: Member): number {
    return [...this.loans.values()].filter((loan) => loan.member === member).length;
  }
}
