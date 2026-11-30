// The composition root: the only module that knows both the domain and the adapters.
import { ConsoleNotifier } from "./adapters/consoleNotifier.ts";
import { GradebookTranscripts } from "./adapters/gradebookTranscripts.ts";
import type { InMemoryEnrolments, InMemoryStudents } from "./adapters/inMemory.ts";
import { EnrolmentService } from "./domain/enrolmentService.ts";
import type { LegacyGradebook } from "./legacy/gradebook.ts";

export function enrolmentService(
  students: InMemoryStudents,
  enrolments: InMemoryEnrolments,
  gradebook: LegacyGradebook,
): EnrolmentService {
  return new EnrolmentService(students, enrolments, new GradebookTranscripts(gradebook), new ConsoleNotifier());
}
