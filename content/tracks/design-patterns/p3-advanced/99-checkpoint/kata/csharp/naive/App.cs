using Dojo.Adapters;
using Dojo.Domain;
using Dojo.Legacy;

namespace Dojo;

/// <summary>The composition root: the only place that knows both the domain and the adapters.</summary>
public static class App
{
    public static EnrolmentService EnrolmentService(InMemoryStudents students, InMemoryEnrolments enrolments, LegacyGradebook gradebook) =>
        new(students, enrolments, new GradebookTranscripts(gradebook), new ConsoleNotifier());
}
