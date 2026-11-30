using Dojo.Adapters;
using Dojo.Domain;
using Dojo.Legacy;
using Xunit;

namespace Dojo.Tests;

/// <summary>
/// These tests describe the design you are refactoring towards, so the project does not compile
/// until the ports and adapters exist (see README.md). Start with the records and the ports.
/// </summary>
public class EnrolmentServiceTests
{
    private readonly InMemoryStudents students = new();
    private readonly InMemoryEnrolments enrolments = new();
    private readonly LegacyGradebook gradebook = new();

    [Fact]
    public void A_student_with_the_credits_and_the_prerequisite_is_enrolled()
    {
        var service = App.EnrolmentService(students, enrolments, gradebook);
        students.Add(new Student("s1", "Ana", 30));
        gradebook.Put("s1", "MATH101:B+");

        Assert.Equal("enrolled", service.Enrol("s1", new Course("MATH201", 30, 20, "MATH101")));
        Assert.Equal(["MATH201"], enrolments.CoursesOf("s1"));
    }

    [Fact]
    public void A_failed_prerequisite_is_refused()
    {
        var service = App.EnrolmentService(students, enrolments, gradebook);
        students.Add(new Student("s2", "Bo", 30));
        gradebook.Put("s2", "MATH101:F");

        Assert.Equal("refused: needs MATH101", service.Enrol("s2", new Course("MATH201", 30, 20, "MATH101")));
    }
}
