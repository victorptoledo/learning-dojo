// Works, but keeps the credit rule inline instead of running every requirement.
import type { Applicant, Course } from "./model.ts";
import type { Enrolments, Notifier, Students, Transcripts } from "./ports.ts";
import { forCourse } from "./rules.ts";

export class EnrolmentService {
  private readonly students: Students;
  private readonly enrolments: Enrolments;
  private readonly transcripts: Transcripts;
  private readonly notifier: Notifier;

  constructor(students: Students, enrolments: Enrolments, transcripts: Transcripts, notifier: Notifier) {
    this.students = students;
    this.enrolments = enrolments;
    this.transcripts = transcripts;
    this.notifier = notifier;
  }

  enrol(studentId: string, course: Course): string {
    const student = this.students.find(studentId);
    if (student === undefined) {
      throw new RangeError(`unknown student: ${studentId}`);
    }
    if (student.credits < course.minCredits) {
      return `refused: needs ${course.minCredits} credits`;
    }
    const applicant: Applicant = {
      student,
      transcript: this.transcripts.of(studentId),
      enrolments: this.enrolments.coursesOf(studentId),
    };
    for (const requirement of forCourse(course)) {
      if (!requirement.rule.isSatisfiedBy(applicant)) {
        return `refused: ${requirement.reason}`;
      }
    }
    if (this.enrolments.countIn(course.code) >= course.capacity) {
      return "refused: course full";
    }
    this.enrolments.add(studentId, course.code);
    this.notifier.send(student, `enrolled in ${course.code}`);
    return "enrolled";
  }
}
