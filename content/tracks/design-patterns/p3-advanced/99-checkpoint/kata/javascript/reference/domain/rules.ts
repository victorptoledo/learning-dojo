// Every enrolment rule, as specifications; the service only runs them.
import type { Applicant, Course } from "./model.ts";
import { type Specification, spec } from "./specification.ts";

export const MAX_COURSES = 5;

/** A rule an applicant must meet, and the reason given when they do not. */
export interface Requirement {
  readonly rule: Specification<Applicant>;
  readonly reason: string;
}

export function hasCredits(min: number): Specification<Applicant> {
  return spec((applicant) => applicant.student.credits >= min);
}

/** A grade better than F in the course. */
export function passed(course: string): Specification<Applicant> {
  return spec((applicant) => applicant.transcript.some((grade) => grade.course === course && grade.points > 0));
}

export function takingFewerThan(courses: number): Specification<Applicant> {
  return spec((applicant) => applicant.enrolments.length < courses);
}

export function enrolledIn(course: string): Specification<Applicant> {
  return spec((applicant) => applicant.enrolments.includes(course));
}

/** The requirements of a course, in the order their reasons are reported. */
export function forCourse(course: Course): Requirement[] {
  const requirements: Requirement[] = [{ rule: hasCredits(course.minCredits), reason: `needs ${course.minCredits} credits` }];
  if (course.prerequisite !== undefined) {
    requirements.push({ rule: passed(course.prerequisite), reason: `needs ${course.prerequisite}` });
  }
  requirements.push({ rule: takingFewerThan(MAX_COURSES), reason: "too many courses" });
  requirements.push({ rule: enrolledIn(course.code).not(), reason: "already enrolled" });
  return requirements;
}
