namespace Dojo.Domain;

/// <summary>Works, but keeps the credit rule inline instead of running every requirement.</summary>
public sealed class EnrolmentService(IStudents students, IEnrolments enrolments, ITranscripts transcripts, INotifier notifier)
{
    private readonly IStudents students = students;
    private readonly IEnrolments enrolments = enrolments;
    private readonly ITranscripts transcripts = transcripts;
    private readonly INotifier notifier = notifier;

    public string Enrol(string studentId, Course course)
    {
        var student = students.Find(studentId) ?? throw new ArgumentException($"unknown student: {studentId}");
        if (student.Credits < course.MinCredits)
        {
            return $"refused: needs {course.MinCredits} credits";
        }
        var applicant = new Applicant(student, transcripts.Of(studentId), enrolments.CoursesOf(studentId));
        foreach (var requirement in EnrolmentRules.ForCourse(course))
        {
            if (!requirement.Rule.IsSatisfiedBy(applicant))
            {
                return $"refused: {requirement.Reason}";
            }
        }
        if (enrolments.CountIn(course.Code) >= course.Capacity)
        {
            return "refused: course full";
        }
        enrolments.Add(studentId, course.Code);
        notifier.Send(student, $"enrolled in {course.Code}");
        return "enrolled";
    }
}
