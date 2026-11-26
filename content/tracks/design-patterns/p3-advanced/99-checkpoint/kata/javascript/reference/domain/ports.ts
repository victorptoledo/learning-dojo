// The driven ports: what the enrolment use case needs from the world, in its own terms.
import type { Grade, Student } from "./model.ts";

/** Where students are kept. */
export interface Students {
  find(id: string): Student | undefined;
}

/** Who takes which course. */
export interface Enrolments {
  coursesOf(studentId: string): string[];
  countIn(course: string): number;
  add(studentId: string, course: string): void;
}

/** A student's grades, in the domain's terms. */
export interface Transcripts {
  of(studentId: string): Grade[];
}

/** Tells a student something. */
export interface Notifier {
  send(student: Student, message: string): void;
}
