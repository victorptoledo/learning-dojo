namespace Dojo.Domain;

/// <summary>The use case: it gathers what the rules need, runs them and records the enrolment.</summary>
public sealed class EnrolmentService(IStudents students, IEnrolments enrolments, ITranscripts transcripts, INotifier notifier)
{
    private readonly IStudents students = students;
    private readonly IEnrolments enrolments = enrolments;
    private readonly ITranscripts transcripts = transcripts;
    private readonly INotifier notifier = notifier;

    public string Enrol(string studentId, Course course)
    {
        var student = students.Find(studentId) ?? throw new ArgumentException($"unknown student: {studentId}");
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
