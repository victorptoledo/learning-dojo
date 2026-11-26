// Replaces the member-type strings: every rule that varies by type lives here. A class with
// one instance per type, since the dojo compiles with erasableSyntaxOnly (no `enum`).

export class MemberType {
  static readonly STUDENT = new MemberType("STUDENT", 3, 14, (daysLate) => Math.min(500, daysLate * 10));
  static readonly STAFF = new MemberType("STAFF", 10, 28, () => 0);
  static readonly GUEST = new MemberType("GUEST", 1, 7, (daysLate) => daysLate * 50);

  readonly name: string;
  readonly maxLoans: number;
  readonly loanDays: number;
  readonly #lateFee: (daysLate: number) => number;

  private constructor(name: string, maxLoans: number, loanDays: number, lateFee: (daysLate: number) => number) {
    this.name = name;
    this.maxLoans = maxLoans;
    this.loanDays = loanDays;
    this.#lateFee = lateFee;
  }

  static values(): MemberType[] {
    return [MemberType.STUDENT, MemberType.STAFF, MemberType.GUEST];
  }

  static parse(text: string): MemberType {
    const found = MemberType.values().find((type) => type.name.toLowerCase() === text);
    if (found === undefined) throw new RangeError(`unknown member type: ${text}`);
    return found;
  }

  lateFeeCents(daysLate: number): number {
    return this.#lateFee(daysLate);
  }
}
