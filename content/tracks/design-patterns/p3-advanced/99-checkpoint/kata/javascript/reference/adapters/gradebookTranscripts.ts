// Anti-corruption layer: turns the gradebook's strings into grades, skipping what is broken.
import type { Grade } from "../domain/model.ts";
import type { Transcripts } from "../domain/ports.ts";
import type { LegacyGradebook } from "../legacy/gradebook.ts";

const BASE: Record<string, number> = { A: 4.0, B: 3.0, C: 2.0, D: 1.0, F: 0.0 };

export class GradebookTranscripts implements Transcripts {
  readonly #gradebook: LegacyGradebook;

  constructor(gradebook: LegacyGradebook) {
    this.#gradebook = gradebook;
  }

  of(studentId: string): Grade[] {
    const grades: Grade[] = [];
    for (const entry of this.#gradebook.transcript(studentId).split(";")) {
      const [course, letter, ...rest] = entry.split(":");
      if (course === undefined || letter === undefined || rest.length > 0 || course.trim() === "") {
        continue;
      }
      const value = points(letter.trim());
      if (value !== undefined) {
        grades.push({ course: course.trim(), points: value });
      }
    }
    return grades;
  }
}

/** A to F, with an optional + or - worth 0.3; A+ stays 4.0 and F is always 0.0. */
function points(letter: string): number | undefined {
  const base = BASE[letter[0] ?? ""];
  if (base === undefined || letter.length > 2) {
    return undefined;
  }
  const sign = letter[1];
  if (sign === undefined) {
    return base;
  }
  if (sign !== "+" && sign !== "-") {
    return undefined;
  }
  if (base === 0) {
    return 0;
  }
  return sign === "+" ? Math.min(4.0, base + 0.3) : base - 0.3;
}
