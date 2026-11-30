using Dojo.Legacy;

namespace Dojo.Domain;

/// <summary>
/// Enrols students in courses. Everything lives here: the students, the enrolments, the
/// gradebook and the mail, all static, so nothing can be replaced in a test.
/// </summary>
public class EnrolmentService
{
    /// <summary>student id -> (name, credits)</summary>
    public static readonly Dictionary<string, (string Name, int Credits)> Students = [];
    /// <summary>student id -> course codes</summary>
    public static readonly Dictionary<string, List<string>> Enrolments = [];
    public static LegacyGradebook Gradebook = new();

    public string Enrol(string studentId, string course, int capacity, int minCredits, string? prerequisite)
    {
        if (!Students.TryGetValue(studentId, out var student))
        {
            throw new ArgumentException($"unknown student: {studentId}");
        }
        if (student.Credits < minCredits)
        {
            return $"refused: needs {minCredits} credits";
        }
        if (prerequisite is not null)
        {
            var passed = false;
            foreach (var entry in Gradebook.Transcript(studentId).Split(';'))
            {
                var parts = entry.Split(':');
                if (parts.Length == 2 && parts[0].Trim() == prerequisite && !parts[1].Trim().StartsWith('F'))
                {
                    passed = true;
                }
            }
            if (!passed)
            {
                return $"refused: needs {prerequisite}";
            }
        }
        if (!Enrolments.TryGetValue(studentId, out var mine))
        {
            mine = [];
            Enrolments[studentId] = mine;
        }
        if (mine.Count >= 5)
        {
            return "refused: too many courses";
        }
        if (mine.Contains(course))
        {
            return "refused: already enrolled";
        }
        var taken = Enrolments.Values.Count(courses => courses.Contains(course));
        if (taken >= capacity)
        {
            return "refused: course full";
        }
        mine.Add(course);
        Console.WriteLine($"MAIL {student.Name}: enrolled in {course}");
        return "enrolled";
    }
}
