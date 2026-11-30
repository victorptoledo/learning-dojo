# Course Enrolment (C#)

`Dojo.Domain.EnrolmentService` decides who may take a course. It keeps the students and the
enrolments in public static dictionaries, parses the registrar's 2006 gradebook strings
inline, hides five business rules in one `if` ladder and prints its mail to the console.
Nothing in it can be replaced in a test, and every new rule means editing the ladder.

Use this phase's patterns together:

- **repositories** behind **ports** the domain defines in its own terms;
- **specifications** for the rules, so each one is named, tested alone and combined;
- an **anti-corruption layer** that turns the gradebook's strings into grade points;
- **constructor injection**, with one **composition root** (`Dojo.App`) that is the only place
  knowing both the domain and the adapters.

`Dojo.Legacy.LegacyGradebook` is a library: do not change it.

## The target design

| Type | What it does |
| --- | --- |
| `Domain.Student` | record `(string Id, string Name, int Credits)` |
| `Domain.Course` | record built with `(string code, int capacity, int minCredits, string? prerequisite = null)`, with properties `Code`, `Capacity`, `MinCredits`, `Prerequisite`. Validates: blank code → `ArgumentException("course code is required")`, capacity below 1, negative credits (all `ArgumentException`) |
| `Domain.Grade` | record `(string Course, double Points)` |
| `Domain.Applicant` | record `(Student Student, IReadOnlyList<Grade> Transcript, IReadOnlyList<string> Enrolments)`: what the rules look at |
| `Domain.ISpecification<T>` | `bool IsSatisfiedBy(T candidate)` |
| `Domain.Specification` | static: `Of<T>(Func<T, bool>)`, and the extension methods `And`, `Or` and `Not` |
| `Domain.Requirement` | record `(ISpecification<Applicant> Rule, string Reason)` |
| `Domain.EnrolmentRules` | static: `const int MaxCourses = 5`; `HasCredits(int min)`, `Passed(string course)` (a grade above 0.0 in that course), `TakingFewerThan(int courses)`, `EnrolledIn(string course)`; `IReadOnlyList<Requirement> ForCourse(Course)` |
| port `Domain.IStudents` | `Student? Find(string id)` |
| port `Domain.IEnrolments` | `IReadOnlyList<string> CoursesOf(string studentId)`, `int CountIn(string course)`, `void Add(string studentId, string course)` |
| port `Domain.ITranscripts` | `IReadOnlyList<Grade> Of(string studentId)` |
| port `Domain.INotifier` | `void Send(Student student, string message)` |
| `Domain.EnrolmentService` | `EnrolmentService(IStudents, IEnrolments, ITranscripts, INotifier)`; `string Enrol(string studentId, Course course)` |
| `Adapters.InMemoryStudents : IStudents` | plus `Add(Student)` |
| `Adapters.InMemoryEnrolments : IEnrolments` | |
| `Adapters.GradebookTranscripts : ITranscripts` | `GradebookTranscripts(LegacyGradebook)`: the anti-corruption layer |
| `Adapters.ConsoleNotifier : INotifier` | prints `MAIL <name>: <message>` |
| `Dojo.App` | `static EnrolmentService EnrolmentService(InMemoryStudents, InMemoryEnrolments, LegacyGradebook)` |

`Enrol` keeps today's behaviour:

- An unknown student throws `ArgumentException($"unknown student: {id}")`.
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
- `And`, `Or` and `Not`, and each rule of `EnrolmentRules` on its own.
- The translation of messy gradebook rows.
- The composition root, end to end with the real gradebook.
- The structure, by reflection and by reading your sources: the four ports are interfaces in
  `Dojo.Domain` and `EnrolmentService` holds its four ports and nothing else;
  `Domain/EnrolmentService.cs` has no static state and mentions neither credits nor points (the
  rules live in `EnrolmentRules`); no file in `Domain/` mentions `Dojo.Adapters`, `Dojo.Legacy`,
  `LegacyGradebook`, `InMemory` or `Console.`; only `Adapters/`, `Legacy/` and `App.cs` mention
  the gradebook.

The visible tests describe the target design, so the project does not compile until the ports
and adapters exist. Start with the records and the ports, then move each rule into a
specification.
