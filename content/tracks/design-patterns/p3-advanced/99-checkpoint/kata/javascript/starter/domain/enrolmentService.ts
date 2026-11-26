// Enrols students in courses. Everything lives here: the students, the enrolments, the
// gradebook and the mail, all module-level, so nothing can be replaced in a test.
import { LegacyGradebook } from "../legacy/gradebook.ts";

/** student id -> name and credits */
export const STUDENTS = new Map<string, { name: string; credits: number }>();
/** student id -> course codes */
export const ENROLMENTS = new Map<string, string[]>();
export const GRADEBOOK = new LegacyGradebook();

export class EnrolmentService {
  enrol(studentId: string, course: string, capacity: number, minCredits: number, prerequisite?: string): string {
    const student = STUDENTS.get(studentId);
    if (student === undefined) {
      throw new RangeError(`unknown student: ${studentId}`);
    }
    if (student.credits < minCredits) {
      return `refused: needs ${minCredits} credits`;
    }
    if (prerequisite !== undefined) {
      let passed = false;
      for (const entry of GRADEBOOK.transcript(studentId).split(";")) {
        const parts = entry.split(":");
        if (parts.length === 2 && parts[0]?.trim() === prerequisite && !parts[1]?.trim().startsWith("F")) {
          passed = true;
        }
      }
      if (!passed) {
        return `refused: needs ${prerequisite}`;
      }
    }
    const mine = ENROLMENTS.get(studentId) ?? [];
    ENROLMENTS.set(studentId, mine);
    if (mine.length >= 5) {
      return "refused: too many courses";
    }
    if (mine.includes(course)) {
      return "refused: already enrolled";
    }
    const taken = [...ENROLMENTS.values()].filter((courses) => courses.includes(course)).length;
    if (taken >= capacity) {
      return "refused: course full";
    }
    mine.push(course);
    console.log(`MAIL ${student.name}: enrolled in ${course}`);
    return "enrolled";
  }
}
