// These tests describe the design you are refactoring towards, so they do not type-check
// until the ports and adapters exist (see README.md). Start with the model and the ports.
import assert from "node:assert/strict";
import { test } from "node:test";
import { InMemoryEnrolments, InMemoryStudents } from "../adapters/inMemory.ts";
import { enrolmentService } from "../app.ts";
import { Course } from "../domain/model.ts";
import { LegacyGradebook } from "../legacy/gradebook.ts";

test("a student with the credits and the prerequisite is enrolled", () => {
  const students = new InMemoryStudents();
  const enrolments = new InMemoryEnrolments();
  const gradebook = new LegacyGradebook();
  const service = enrolmentService(students, enrolments, gradebook);
  students.add({ id: "s1", name: "Ana", credits: 30 });
  gradebook.put("s1", "MATH101:B+");

  assert.equal(service.enrol("s1", new Course("MATH201", 30, 20, "MATH101")), "enrolled");
  assert.deepEqual(enrolments.coursesOf("s1"), ["MATH201"]);
});

test("a failed prerequisite is refused", () => {
  const students = new InMemoryStudents();
  const gradebook = new LegacyGradebook();
  const service = enrolmentService(students, new InMemoryEnrolments(), gradebook);
  students.add({ id: "s2", name: "Bo", credits: 30 });
  gradebook.put("s2", "MATH101:F");

  assert.equal(service.enrol("s2", new Course("MATH201", 30, 20, "MATH101")), "refused: needs MATH101");
});
