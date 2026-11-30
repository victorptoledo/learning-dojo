// The library's whole back office in one class, grown over eight years. It works, and the
// characterisation tests prove it. Your job is to make it changeable without changing what it
// does. See README.md for the rules.
import { addDays, daysBetween } from "./dates.ts";

export class LibraryService {
  // isbn -> [title, "in" or "out"]
  private readonly books = new Map<string, [string, string]>();
  // member id -> "student", "staff" or "guest"
  private readonly members = new Map<string, string>();
  // isbn -> [member id, due day]
  private readonly loans = new Map<string, [string, string]>();
  // member id -> unpaid fines in cents
  private readonly fineCents = new Map<string, number>();
  private readonly sent: string[] = [];

  addBook(isbn: string, title: string | undefined): void {
    if (isbn.trim() === "") throw new RangeError("isbn is required");
    if (title === undefined || title.trim() === "") throw new RangeError("title is required");
    if (this.books.has(isbn)) throw new RangeError(`book exists: ${isbn}`);
    this.books.set(isbn, [title, "in"]);
  }

  addMember(id: string, type: string): void {
    if (id.trim() === "") throw new RangeError("member id is required");
    if (type !== "student" && type !== "staff" && type !== "guest") {
      throw new RangeError(`unknown member type: ${type}`);
    }
    if (this.members.has(id)) throw new RangeError(`member exists: ${id}`);
    this.members.set(id, type);
    this.fineCents.set(id, 0);
  }

  borrow(memberId: string, isbn: string, today: string): string {
    const type = this.members.get(memberId);
    if (type === undefined) throw new RangeError(`unknown member: ${memberId}`);
    const book = this.books.get(isbn);
    if (book === undefined) throw new RangeError(`unknown book: ${isbn}`);
    if (book[1] === "out") throw new Error(`already on loan: ${isbn}`);
    if ((this.fineCents.get(memberId) ?? 0) > 500) throw new Error(`unpaid fines: ${memberId}`);
    let count = 0;
    for (const loan of this.loans.values()) {
      if (loan[0] === memberId) count++;
    }
    let max: number;
    if (type === "student") {
      max = 3;
    } else if (type === "staff") {
      max = 10;
    } else {
      max = 1;
    }
    if (count >= max) throw new Error(`loan limit reached: ${memberId}`);
    let due: string;
    if (type === "student") {
      due = addDays(today, 14);
    } else if (type === "staff") {
      due = addDays(today, 28);
    } else {
      due = addDays(today, 7);
    }
    book[1] = "out";
    this.loans.set(isbn, [memberId, due]);
    this.sent.push(`${memberId}: you borrowed "${book[0]}", due ${due}`);
    return due;
  }

  giveBack(memberId: string, isbn: string, today: string): number {
    const loan = this.loans.get(isbn);
    if (loan === undefined || loan[0] !== memberId) {
      throw new Error(`${memberId} has not borrowed ${isbn}`);
    }
    const daysLate = Math.max(0, daysBetween(loan[1], today));
    const type = this.members.get(memberId);
    let fee: number;
    if (type === "student") {
      fee = Math.min(500, daysLate * 10);
    } else if (type === "staff") {
      fee = 0;
    } else {
      fee = daysLate * 50;
    }
    this.loans.delete(isbn);
    const book = this.books.get(isbn) ?? ["", "in"];
    book[1] = "in";
    this.fineCents.set(memberId, (this.fineCents.get(memberId) ?? 0) + fee);
    if (fee > 0) {
      const money = `${Math.floor(fee / 100)}.${String(fee % 100).padStart(2, "0")}`;
      this.sent.push(`${memberId}: "${book[0]}" was ${daysLate} days late, fee ${money}`);
    }
    return fee;
  }

  payFine(memberId: string, cents: number): void {
    if (!this.members.has(memberId)) throw new RangeError(`unknown member: ${memberId}`);
    if (cents <= 0) throw new RangeError("payment must be positive");
    const owed = this.fineCents.get(memberId) ?? 0;
    if (cents > owed) throw new RangeError(`payment exceeds fines: ${owed}`);
    this.fineCents.set(memberId, owed - cents);
  }

  fines(memberId: string): number {
    if (!this.members.has(memberId)) throw new RangeError(`unknown member: ${memberId}`);
    return this.fineCents.get(memberId) ?? 0;
  }

  overdueReport(today: string): string {
    const lines = new Map<string, string>();
    for (const [isbn, loan] of this.loans) {
      if (loan[1] < today) {
        const days = daysBetween(loan[1], today);
        const title = this.books.get(isbn)?.[0];
        lines.set(`${loan[0]}|${isbn}`, `${loan[0]} ${title} (${days} days)`);
      }
    }
    if (lines.size === 0) return "Nothing overdue";
    let out = `Overdue on ${today}:`;
    for (const key of [...lines.keys()].sort()) {
      out += `\n- ${lines.get(key)}`;
    }
    return out;
  }

  outbox(): string[] {
    return [...this.sent];
  }
}
