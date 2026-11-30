# Course Enrolment (Python)

`domain/enrolment_service.py` decides who may take a course. It keeps the students and the
enrolments in module-level dicts, parses the registrar's 2006 gradebook strings inline, hides
five business rules in one `if` ladder and prints its mail to the console. Nothing in it can be
replaced in a test, and every new rule means editing the ladder.

Use this phase's patterns together:

- **repositories** behind **ports** the domain defines in its own terms (`Protocol`s);
- **specifications** for the rules, so each one is named, tested alone and combined;
- an **anti-corruption layer** that turns the gradebook's strings into grade points;
- **constructor injection**, with one **composition root** (`app.py`) that is the only module
  knowing both the domain and the adapters.

`legacy/gradebook.py` is a library: do not change it.

## The target design

| Where | What |
| --- | --- |
| `domain/model.py` | frozen dataclasses: `Student(student_id, name, credits)`; `Course(code, capacity, min_credits, prerequisite=None)`, which validates itself (blank code → `ValueError("course code is required")`, capacity below 1, negative credits); `Grade(course, points)`; `Applicant(student, transcript, enrolments)` with tuples: what the rules look at |
| `domain/specification.py` | abstract `Specification[T]` with `is_satisfied_by(candidate)`, combined with `&`, `\|` and `~` (`__and__`, `__or__`, `__invert__`), and `spec(predicate)` that wraps a plain function |
| `domain/rules.py` | `MAX_COURSES = 5`; `has_credits(minimum)`, `passed(course)` (a grade above 0.0 in that course), `taking_fewer_than(courses)`, `enrolled_in(course)`, each returning a `Specification[Applicant]`; frozen `Requirement(rule, reason)`; `for_course(course) -> list[Requirement]` |
| `domain/ports.py` | four `@runtime_checkable` Protocols: `Students` (`find(student_id) -> Student \| None`), `Enrolments` (`courses_of(student_id) -> list[str]`, `count_in(course) -> int`, `add(student_id, course)`), `Transcripts` (`of(student_id) -> list[Grade]`), `Notifier` (`send(student, message)`) |
| `domain/enrolment_service.py` | `EnrolmentService(students, enrolments, transcripts, notifier)` and `enrol(student_id, course) -> str` |
| `adapters/in_memory.py` | `InMemoryStudents` (plus `add(student)`) and `InMemoryEnrolments` |
| `adapters/gradebook_transcripts.py` | `GradebookTranscripts(gradebook)`: the anti-corruption layer |
| `adapters/console_notifier.py` | `ConsoleNotifier` prints `MAIL <name>: <message>` |
| `app.py` | `enrolment_service(students, enrolments, gradebook)` wires the real adapters |

`enrol` keeps today's behaviour:

- An unknown student raises `ValueError(f"unknown student: {student_id}")`.
- `for_course` lists the requirements in this order, and the first one not met is the answer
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
- `&`, `|` and `~`, and each rule of `domain/rules.py` on its own.
- The translation of messy gradebook rows.
- The composition root, end to end with the real gradebook.
- The structure, by reading your modules: the four ports are Protocols and `EnrolmentService`
  holds the four objects it is given and nothing else; `domain/enrolment_service.py` has no
  module or class state and no name mentioning credits or points (the rules live in
  `domain/rules.py`); no module in `domain/` imports `adapters`, `legacy` or `app`, names an
  `InMemory...` class or `LegacyGradebook`, or calls `print`; only `adapters/`, `legacy/` and
  `app.py` mention the gradebook.

The visible tests describe the target design, so they fail to import until the ports and
adapters exist. Start with the model and the ports, then move each rule into a specification.
