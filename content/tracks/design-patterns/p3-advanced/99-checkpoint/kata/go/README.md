# Course Enrolment (Go)

`domain.Enrol` decides who may take a course. It keeps the students and the enrolments in
package-level maps, parses the registrar's 2006 gradebook strings inline, hides five business
rules in one `if` ladder and prints its mail to the console. Nothing in it can be replaced in a
test, and every new rule means editing the ladder.

Use this phase's patterns together, with Go packages as the boundaries:

- **repositories** behind **ports** the domain (package `dojo/school/domain`) defines in its own
  terms;
- **specifications** for the rules, so each one is named, tested alone and combined;
- an **anti-corruption layer** (package `dojo/school/adapters`) that turns the gradebook's
  strings into grade points;
- **constructor injection**, with one **composition root** (`app.go`, package `school`) that is
  the only file knowing both the domain and the adapters.

`legacy/gradebook.go` is a library: do not change it.

## The target design

| Where | What |
| --- | --- |
| `domain/model.go` | `Student{ID, Name, Credits}`; `Course{Code, Capacity, MinCredits, Prerequisite}` (`""` when there is none) built by `NewCourse(code, capacity, minCredits, prerequisite) (Course, error)`, which wraps `ErrInvalidCourse` for a blank code (`"invalid course: code is required"`), a capacity below 1 or negative credits; `Grade{Course, Points}`; `Applicant{Student, Transcript, Enrolments}`: what the rules look at; `ErrUnknownStudent` |
| `domain/specification.go` | `type Specification[T any] func(T) bool` with the methods `IsSatisfiedBy`, `And`, `Or` and `Not` |
| `domain/rules.go` | `MaxCourses = 5`; `HasCredits(minimum)`, `Passed(course)` (a grade above 0 in that course), `TakingFewerThan(n)`, `EnrolledIn(course)`, each a `Specification[Applicant]`; `Requirement{Rule, Reason}`; `ForCourse(course) []Requirement` |
| `domain/ports.go` | `Students` (`Find(id) (Student, bool)`), `Enrolments` (`CoursesOf(studentID) []string`, `CountIn(course) int`, `Add(studentID, course)`), `Transcripts` (`Of(studentID) []Grade`) with a `TranscriptsFunc` adapter, `Notifier` (`Send(student, message)`) with a `NotifierFunc` adapter |
| `domain/service.go` | `NewEnrolmentService(students, enrolments, transcripts, notifier) *EnrolmentService` and `Enrol(studentID, course) (string, error)` |
| `adapters/memory.go` | `NewInMemoryStudents()` (with `Add(student) error`; an existing id is an error) and `NewInMemoryEnrolments()` |
| `adapters/gradebook.go` | `NewGradebookTranscripts(gradebook)`: the anti-corruption layer |
| `adapters/console.go` | `ConsoleNotifier` prints `MAIL <name>: <message>` |
| `app.go` | `EnrolmentService(students, enrolments, gradebook)` wires the real adapters |

`Enrol` keeps today's behaviour:

- An unknown student is the error `unknown student: <id>`, wrapping `ErrUnknownStudent`.
- `ForCourse` lists the requirements in this order, and the first one not met is the answer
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
- `And`, `Or` and `Not`, and each rule of `domain/rules.go` on its own.
- The translation of messy gradebook rows.
- The composition root, end to end with the real gradebook.
- The structure, read from your code: the four ports are interfaces and `EnrolmentService` has
  exactly four fields, one per port; `domain/service.go` has no package-level `var` and no name
  mentioning credits or points (the rules live in `domain/rules.go`); no file in `domain/`
  imports `dojo/school`, `dojo/school/adapters`, `dojo/school/legacy` or `os`, calls
  `fmt.Print...` or names an `InMemory...` type; only `adapters/`, `legacy/` and `app.go`
  mention the gradebook.
- `go vet` and `gofmt` are happy, in every package.

The visible tests in `enrolment_test.go` describe the target design, so they do not compile
until the ports and adapters exist. Start with the model and the ports, then move each rule
into a specification.
