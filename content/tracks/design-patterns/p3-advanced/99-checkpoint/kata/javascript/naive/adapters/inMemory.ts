// In-memory repositories behind the Students and Enrolments ports.
import type { Student } from "../domain/model.ts";
import type { Enrolments, Students } from "../domain/ports.ts";

export class InMemoryStudents implements Students {
  readonly #byId = new Map<string, Student>();

  add(student: Student): void {
    if (this.#byId.has(student.id)) {
      throw new RangeError(`student already exists: ${student.id}`);
    }
    this.#byId.set(student.id, student);
  }

  find(id: string): Student | undefined {
    return this.#byId.get(id);
  }
}

export class InMemoryEnrolments implements Enrolments {
  readonly #byStudent = new Map<string, string[]>();

  coursesOf(studentId: string): string[] {
    return [...(this.#byStudent.get(studentId) ?? [])];
  }

  countIn(course: string): number {
    return [...this.#byStudent.values()].filter((courses) => courses.includes(course)).length;
  }

  add(studentId: string, course: string): void {
    const courses = this.#byStudent.get(studentId) ?? [];
    courses.push(course);
    this.#byStudent.set(studentId, courses);
  }
}
