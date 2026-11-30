import assert from "node:assert/strict";
import { readdirSync } from "node:fs";
import { test } from "node:test";
import { GradebookTranscripts } from "../adapters/gradebookTranscripts.ts";
import { InMemoryEnrolments, InMemoryStudents } from "../adapters/inMemory.ts";
import { enrolmentService } from "../app.ts";
import { EnrolmentService } from "../domain/enrolmentService.ts";
import { type Applicant, Course, type Grade, type Student } from "../domain/model.ts";
import type { Notifier, Transcripts } from "../domain/ports.ts";
import { MAX_COURSES, enrolledIn, forCourse, hasCredits, passed, takingFewerThan } from "../domain/rules.ts";
import { spec } from "../domain/specification.ts";
import { LegacyGradebook } from "../legacy/gradebook.ts";
import { code, rawSource } from "./support.ts";

const ALGEBRA = new Course("MATH201", 2, 20, "MATH101");
const ART = new Course("ART100", 30, 0);

function world() {
  const students = new InMemoryStudents();
  const enrolments = new InMemoryEnrolments();
  const grades = new Map<string, Grade[]>();
  const mails: string[] = [];
  const transcripts: Transcripts = { of: (id) => grades.get(id) ?? [] };
  const notifier: Notifier = { send: (student, message) => void mails.push(`${student.name}: ${message}`) };
  const service = new EnrolmentService(students, enrolments, transcripts, notifier);
  const student = (id: string, credits: number) => students.add({ id, name: `name-${id}`, credits });
  return { students, enrolments, grades, mails, transcripts, notifier, service, student };
}

const applicant = (credits: number, transcript: Grade[] = [], enrolments: string[] = []): Applicant => ({
  student: { id: "x", name: "X", credits },
  transcript,
  enrolments,
});

// ---- the use case ---------------------------------------------------------------

test("a student who meets every rule is enrolled and told", () => {
  const w = world();
  w.student("s1", 30);
  w.grades.set("s1", [{ course: "MATH101", points: 3.3 }]);
  assert.equal(w.service.enrol("s1", ALGEBRA), "enrolled");
  assert.deepEqual(w.enrolments.coursesOf("s1"), ["MATH201"]);
  assert.deepEqual(w.mails, ["name-s1: enrolled in MATH201"]);
});

test("an unknown student is an error", () => {
  assert.throws(() => world().service.enrol("ghost", ART), { name: "RangeError", message: "unknown student: ghost" });
});

test("refusals come in the order of the rules", () => {
  const w = world();
  w.student("low", 10);
  assert.equal(w.service.enrol("low", ALGEBRA), "refused: needs 20 credits", "credits are checked first");
  w.student("nopre", 20);
  assert.equal(w.service.enrol("nopre", ALGEBRA), "refused: needs MATH101", "exactly the minimum is enough credits");
  w.student("failed", 40);
  w.grades.set("failed", [{ course: "MATH101", points: 0 }]);
  assert.equal(w.service.enrol("failed", ALGEBRA), "refused: needs MATH101", "an F does not pass the prerequisite");
  w.student("busy", 40);
  for (const course of ["A1", "A2", "A3", "A4", "A5"]) {
    w.enrolments.add("busy", course);
  }
  assert.equal(w.service.enrol("busy", ART), "refused: too many courses");
  w.student("twice", 40);
  w.enrolments.add("twice", "ART100");
  assert.equal(w.service.enrol("twice", ART), "refused: already enrolled");
});

test("a full course is refused last", () => {
  const w = world();
  for (const id of ["a", "b", "c"]) {
    w.student(id, 40);
    w.grades.set(id, [{ course: "MATH101", points: 0.7 }]);
  }
  assert.equal(w.service.enrol("a", ALGEBRA), "enrolled", "a D- passes");
  assert.equal(w.service.enrol("b", ALGEBRA), "enrolled");
  assert.equal(w.service.enrol("c", ALGEBRA), "refused: course full");
});

test("a refusal records nothing and tells nobody", () => {
  const w = world();
  w.student("low", 0);
  w.service.enrol("low", ALGEBRA);
  assert.deepEqual(w.enrolments.coursesOf("low"), []);
  assert.equal(w.enrolments.countIn("MATH201"), 0);
  assert.deepEqual(w.mails, []);
});

test("courses validate themselves", () => {
  assert.throws(() => new Course(" ", 1, 0), { message: "course code is required" });
  assert.throws(() => new Course("X", 0, 0), RangeError);
  assert.throws(() => new Course("X", 1, -1), RangeError);
});

// ---- specifications -------------------------------------------------------------

test("specifications combine with and, or and not", () => {
  const even = spec((n: number) => n % 2 === 0);
  const positive = spec((n: number) => n > 0);
  assert.equal(even.and(positive).isSatisfiedBy(4), true);
  assert.equal(even.and(positive).isSatisfiedBy(-4), false);
  assert.equal(even.or(positive).isSatisfiedBy(3), true);
  assert.equal(even.or(positive).isSatisfiedBy(-3), false);
  assert.equal(even.not().isSatisfiedBy(3), true);
  assert.equal(even.not().isSatisfiedBy(2), false);
  assert.equal(even.not().and(positive.not()).isSatisfiedBy(-3), true);
});

test("each rule is a specification on its own", () => {
  assert.equal(hasCredits(20).isSatisfiedBy(applicant(20)), true);
  assert.equal(hasCredits(20).isSatisfiedBy(applicant(19)), false);

  const transcript = [{ course: "MATH101", points: 0.7 }, { course: "PHYS101", points: 0 }];
  assert.equal(passed("MATH101").isSatisfiedBy(applicant(0, transcript)), true);
  assert.equal(passed("PHYS101").isSatisfiedBy(applicant(0, transcript)), false);
  assert.equal(passed("CHEM101").isSatisfiedBy(applicant(0, transcript)), false);

  assert.equal(takingFewerThan(2).isSatisfiedBy(applicant(0, [], ["A"])), true);
  assert.equal(takingFewerThan(2).isSatisfiedBy(applicant(0, [], ["A", "B"])), false);
  assert.equal(enrolledIn("A").isSatisfiedBy(applicant(0, [], ["A"])), true);
  assert.equal(enrolledIn("B").isSatisfiedBy(applicant(0, [], ["A"])), false);
});

test("a course lists its requirements in order", () => {
  assert.deepEqual(
    forCourse(ALGEBRA).map((requirement) => requirement.reason),
    ["needs 20 credits", "needs MATH101", "too many courses", "already enrolled"],
  );
  assert.deepEqual(
    forCourse(ART).map((requirement) => requirement.reason),
    ["needs 0 credits", "too many courses", "already enrolled"],
    "no prerequisite, no prerequisite rule",
  );
  assert.equal(MAX_COURSES, 5);
});

// ---- anti-corruption layer ------------------------------------------------------

test("the gradebook is translated into grade points", () => {
  const gradebook = new LegacyGradebook();
  gradebook.put("s1", "MATH101:B+;PHYS201:C;;broken;CHEM:Q;BIO:A+;ART:F-;HIST:D-;GEO:B-; LAT : A");
  const grades = new GradebookTranscripts(gradebook).of("s1");
  assert.deepEqual(
    grades.map((grade) => grade.course),
    ["MATH101", "PHYS201", "BIO", "ART", "HIST", "GEO", "LAT"],
    "broken entries and unknown letters are skipped",
  );
  const expected = [3.3, 2.0, 4.0, 0.0, 0.7, 2.7, 4.0];
  grades.forEach((grade, i) => {
    assert.ok(Math.abs(grade.points - (expected[i] ?? NaN)) < 1e-9, `${grade.course}: ${grade.points}`);
  });
  assert.deepEqual(new GradebookTranscripts(gradebook).of("nobody"), []);
});

test("the composition root wires the real adapters", () => {
  const students = new InMemoryStudents();
  const gradebook = new LegacyGradebook();
  const root = enrolmentService(students, new InMemoryEnrolments(), gradebook);
  students.add({ id: "s9", name: "Rui", credits: 25 } satisfies Student);
  gradebook.put("s9", "MATH101:D");
  assert.equal(root.enrol("s9", ALGEBRA), "enrolled");
  students.add({ id: "s8", name: "Eva", credits: 25 });
  gradebook.put("s8", "MATH101:F");
  assert.equal(root.enrol("s8", ALGEBRA), "refused: needs MATH101");
});

// ---- structure ------------------------------------------------------------------

test("structure: the ports are interfaces and the service holds only them", () => {
  for (const port of ["Students", "Enrolments", "Transcripts", "Notifier"]) {
    assert.match(code("domain/ports.ts"), new RegExp(`interface\\s+${port}\\b`), `${port} must be an interface (a port) in domain/ports.ts`);
  }
  assert.match(code("domain/specification.ts"), /interface\s+Specification\b/, "Specification should be an interface");
  const w = world();
  const held = Object.values(w.service);
  const given = [w.students, w.enrolments, w.transcripts, w.notifier];
  assert.ok(held.length === 4 && given.every((port) => held.includes(port)), "EnrolmentService holds its four ports and nothing else");
});

test("structure: the rules live in specifications, not in the service", () => {
  const service = code("domain/enrolmentService.ts");
  assert.doesNotMatch(service, /credits|points/i, "EnrolmentService should mention neither credits nor points: the rules live in domain/rules.ts");
  assert.doesNotMatch(service, /\bstatic\b/, "EnrolmentService should hold no static state");
  assert.doesNotMatch(service, /^(export\s+)?(let|const|var)\s/m, "domain/enrolmentService.ts should hold no module state");
});

const sources = (folder: string) =>
  (readdirSync(new URL(`../${folder}`, import.meta.url), { recursive: true }) as string[])
    .map((file) => file.replaceAll("\\", "/"))
    .filter((file) => file.endsWith(".ts"))
    .map((file) => (folder === "." ? file : `${folder}/${file}`));

test("structure: the domain depends on nothing outside it", () => {
  const domain = sources("domain");
  assert.ok(domain.length >= 5, "expected the model, the specification, the rules, the ports and the service in domain/");
  for (const file of domain) {
    const text = code(file);
    assert.doesNotMatch(rawSource(file), /from\s+["']\.\.\/(adapters|legacy|app)/, `${file} must not depend on the adapters, the gradebook or the app`);
    assert.doesNotMatch(text, /\b(InMemory\w*|LegacyGradebook)\b/, `${file} names an adapter or the gradebook`);
    assert.doesNotMatch(text, /\bconsole\./, `${file} must not print: that is an adapter's job`);
  }
  for (const file of sources(".")) {
    if (file.startsWith("adapters/") || file.startsWith("legacy/") || file.startsWith("tests/") || file.startsWith("node_modules/") || file === "app.ts") {
      continue;
    }
    assert.doesNotMatch(code(file), /\bLegacyGradebook\b/, `${file}: only the adapters and app.ts may know the gradebook`);
  }
});
