namespace Dojo.Domain;

/// <summary>A rule an applicant must meet, and the reason given when they do not.</summary>
public sealed record Requirement(ISpecification<Applicant> Rule, string Reason);

/// <summary>Every enrolment rule, as specifications; the service only runs them.</summary>
public static class EnrolmentRules
{
    public const int MaxCourses = 5;

    public static ISpecification<Applicant> HasCredits(int min) =>
        Specification.Of<Applicant>(applicant => applicant.Student.Credits >= min);

    /// <summary>A grade better than F in the course.</summary>
    public static ISpecification<Applicant> Passed(string course) =>
        Specification.Of<Applicant>(applicant => applicant.Transcript.Any(grade => grade.Course == course && grade.Points > 0));

    public static ISpecification<Applicant> TakingFewerThan(int courses) =>
        Specification.Of<Applicant>(applicant => applicant.Enrolments.Count < courses);

    public static ISpecification<Applicant> EnrolledIn(string course) =>
        Specification.Of<Applicant>(applicant => applicant.Enrolments.Contains(course));

    /// <summary>The requirements of a course, in the order their reasons are reported.</summary>
    public static IReadOnlyList<Requirement> ForCourse(Course course)
    {
        List<Requirement> requirements = [new(HasCredits(course.MinCredits), $"needs {course.MinCredits} credits")];
        if (course.Prerequisite is not null)
        {
            requirements.Add(new(Passed(course.Prerequisite), $"needs {course.Prerequisite}"));
        }
        requirements.Add(new(TakingFewerThan(MaxCourses), "too many courses"));
        requirements.Add(new(EnrolledIn(course.Code).Not(), "already enrolled"));
        return requirements;
    }
}
