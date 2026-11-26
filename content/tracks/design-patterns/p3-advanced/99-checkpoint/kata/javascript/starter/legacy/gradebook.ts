/**
 * The registrar's gradebook library, from 2006. Do not change it: other systems use it.
 * A transcript is one string such as "MATH101:B+;PHYS201:C", or "" when the student has no
 * grades. Old rows may hold empty or broken entries.
 */
export class LegacyGradebook {
  readonly #rows = new Map<string, string>();

  put(studentId: string, transcript: string): void {
    this.#rows.set(studentId, transcript);
  }

  transcript(studentId: string): string {
    return this.#rows.get(studentId) ?? "";
  }
}
