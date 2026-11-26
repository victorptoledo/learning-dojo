# Course Enrolment (TypeScript)

`domain/enrolmentService.ts` decides who may take a course. It keeps the students and the
enrolments in exported module-level maps, parses the registrar's 2006 gradebook strings inline,
hides five business rules in one `if` ladder and prints its mail to the console. Nothing in it
can be replaced in a test, and every new rule means editing the ladder.

Use this phase's patterns together:

- **repositories** behind **ports** the domain defines in its own terms;
- **specifications** for the rules, so each one is named, tested alone and combined;
- an **anti-corruption layer** that turns the gradebook's strings into grade points;
- **constructor injection**, with one **composition root** (`app.ts`) that is the only module
  knowing both the domain and the adapters.

`legacy/gradebook.ts` is a library: do not change it.

## The target design

| Where | What |
| --- | --- |
| `domain/model.ts` | `interface Student { id, name, credits }`; `class Course(code, capacity, minCredits, prerequisite?)`, frozen, which validates itself (blank code → `RangeError("course code is required")`, capacity below 1, negative credits); `interface Grade { course, points }`; `interface Applicant { student, transcript, enrolments }`: what the rules look at |
| `domain/specification.ts` | `interface Specification<T>` with `isSatisfiedBy(candidate)`, `and(other)`, `or(other)` and `not()`, and `spec(predicate)` that builds one from a plain function |
| `domain/rules.ts` | `MAX_COURSES = 5`; `hasCredits(min)`, `passed(course)` (a grade above 0 in that course), `takingFewerThan(courses)`, `enrolledIn(course)`, each a `Specification<Applicant>`; `interface Requirement { rule, reason }`; `forCourse(course): Requirement[]` |
| `domain/ports.ts` | `interface Students { find(id): Student \| undefined }`, `interface Enrolments { coursesOf(studentId): string[]; countIn(course): number; add(studentId, course): void }`, `interface Transcripts { of(studentId): Grade[] }`, `interface Notifier { send(student, message): void }` |
| `domain/enrolmentService.ts` | `new EnrolmentService(students, enrolments, transcripts, notifier)` and `enrol(studentId, course): string` |
| `adapters/inMemory.ts` | `InMemoryStudents` (plus `add(student)`) and `InMemoryEnrolments` |
| `adapters/gradebookTranscripts.ts` | `GradebookTranscripts`, built with the gradebook: the anti-corruption layer |
| `adapters/consoleNotifier.ts` | `ConsoleNotifier` prints `MAIL <name>: <message>` |
| `app.ts` | `enrolmentService(students, enrolments, gradebook)` wires the real adapters |

`enrol` keeps today's behaviour:

- An unknown student throws `RangeError("unknown student: <id>")`.
- `forCourse` lists the requirements in this order, and the first one not met is the answer
  `"refused: " + reason`: `needs <min> credits` (exactly the minimum is enough), `needs <code>`
  (only when the course has a prerequisite), `too many courses` (five or more already),
  `already enrolled`.
- After them, a course with as many students as its capacity answers `"refused: course full"`.
- Otherwise the enrolment is added, the student is told `"enrolled in " + code`, and the answer
  is `"enrolled"`. A refusal records nothing and tells nobody.

The gradebook writes a transcript as `"MATH101:B+;PHYS201:C"`. Letters are worth A 4.0, B 3.0,
C 2.0, D 1.0 and F 0.0; a `+` adds 0.3 and a `-` takes 0.3 off, but A+ stays 4.0 and an F is
always 0.0. Trim spaces around codes and letters, and skip what cannot be read: empty entries,
entries without exactly one colon, and letters outside A–F.

## What the grading tests check

- Every rule, its order and its message; refusals leave no trace; a full course.
- `and`, `or` and `not`, and each rule of `domain/rules.ts` on its own.
- The translation of messy gradebook rows.
- The composition root, end to end with the real gradebook.
- The structure, by reading your sources: the four ports (and `Specification`) are interfaces,
  and `EnrolmentService` holds the four objects it is given and nothing else (keep them as plain
  `private readonly` fields); `domain/enrolmentService.ts` has no module-level or static state
  and mentions neither credits nor points (the rules live in `domain/rules.ts`); no file in
  `domain/` imports from `../adapters`, `../legacy` or `../app`, names an `InMemory...` class or
  `LegacyGradebook`, or uses `console`; only `adapters/`, `legacy/` and `app.ts` mention the
  gradebook.

The visible tests describe the target design, so they do not type-check until the ports and
adapters exist. Start with the model and the ports, then move each rule into a specification.
