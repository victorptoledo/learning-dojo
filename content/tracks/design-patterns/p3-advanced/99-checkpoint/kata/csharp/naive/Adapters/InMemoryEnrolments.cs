using Dojo.Domain;

namespace Dojo.Adapters;

public sealed class InMemoryEnrolments : IEnrolments
{
    private readonly Dictionary<string, List<string>> byStudent = [];

    public IReadOnlyList<string> CoursesOf(string studentId) =>
        byStudent.TryGetValue(studentId, out var courses) ? [.. courses] : [];

    public int CountIn(string course) => byStudent.Values.Count(courses => courses.Contains(course));

    public void Add(string studentId, string course)
    {
        if (!byStudent.TryGetValue(studentId, out var courses))
        {
            courses = [];
            byStudent[studentId] = courses;
        }
        courses.Add(course);
    }
}
