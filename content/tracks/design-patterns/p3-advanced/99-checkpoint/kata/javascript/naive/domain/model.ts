// The enrolment model: plain values the rules look at.

export interface Student {
  readonly id: string;
  readonly name: string;
  readonly credits: number;
}

/** A course offering; `prerequisite` is a course code, or undefined when there is none. */
export class Course {
  readonly code: string;
  readonly capacity: number;
  readonly minCredits: number;
  readonly prerequisite: string | undefined;

  constructor(code: string, capacity: number, minCredits: number, prerequisite?: string) {
    if (code.trim() === "") {
      throw new RangeError("course code is required");
    }
    if (capacity < 1) {
      throw new RangeError("capacity must be at least 1");
    }
    if (minCredits < 0) {
      throw new RangeError("credits cannot be negative");
    }
    this.code = code;
    this.capacity = capacity;
    this.minCredits = minCredits;
    this.prerequisite = prerequisite;
    Object.freeze(this);
  }
}

/** One line of a transcript, in grade points: A is 4.0, F is 0.0. */
export interface Grade {
  readonly course: string;
  readonly points: number;
}

/** What the enrolment rules look at: the student, their grades and their current courses. */
export interface Applicant {
  readonly student: Student;
  readonly transcript: readonly Grade[];
  readonly enrolments: readonly string[];
}
