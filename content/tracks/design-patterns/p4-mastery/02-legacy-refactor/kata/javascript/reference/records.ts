// The values the back office passes around, instead of tuples.
import { daysBetween } from "./dates.ts";
import type { MemberType } from "./memberType.ts";

export interface Book {
  readonly isbn: string;
  readonly title: string;
}

export interface Member {
  readonly id: string;
  readonly type: MemberType;
}

export class Loan {
  readonly member: Member;
  readonly book: Book;
  readonly due: string;

  constructor(member: Member, book: Book, due: string) {
    this.member = member;
    this.book = book;
    this.due = due;
  }

  daysLate(today: string): number {
    return Math.max(0, daysBetween(this.due, today));
  }
}
