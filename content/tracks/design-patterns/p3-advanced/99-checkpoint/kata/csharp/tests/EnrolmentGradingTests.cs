using Dojo.Adapters;
using Dojo.Domain;
using Dojo.Legacy;
using Xunit;
using static Dojo.Tests.GradingSupport;

namespace Dojo.Tests;

public class EnrolmentGradingTests
{
    private static readonly Course Algebra = new("MATH201", 2, 20, "MATH101");
    private static readonly Course Art = new("ART100", 30, 0);

    private readonly InMemoryStudents students = new();
    private readonly InMemoryEnrolments enrolments = new();
    private readonly Grades grades = new();
    private readonly Mailbox mailbox = new();
    private readonly EnrolmentService service;

    public EnrolmentGradingTests() => service = new EnrolmentService(students, enrolments, grades, mailbox);

    private sealed class Grades : ITranscripts
    {
        public Dictionary<string, List<Grade>> ByStudent { get; } = [];

        public IReadOnlyList<Grade> Of(string studentId) => ByStudent.GetValueOrDefault(studentId, []);
    }

    private sealed class Mailbox : INotifier
    {
        public List<string> Mails { get; } = [];

        public void Send(Student student, string message) => Mails.Add($"{student.Name}: {message}");
    }

    private void AddStudent(string id, int credits) => students.Add(new Student(id, $"name-{id}", credits));

    private static Applicant Candidate(int credits, Grade[]? transcript = null, string[]? courses = null) =>
        new(new Student("x", "X", credits), transcript ?? [], courses ?? []);

    // ---- the use case ---------------------------------------------------------------

    [Fact]
    public void A_student_who_meets_every_rule_is_enrolled_and_told()
    {
        AddStudent("s1", 30);
        grades.ByStudent["s1"] = [new Grade("MATH101", 3.3)];
        Assert.Equal("enrolled", service.Enrol("s1", Algebra));
        Assert.Equal(["MATH201"], enrolments.CoursesOf("s1"));
        Assert.Equal(["name-s1: enrolled in MATH201"], mailbox.Mails);
    }

    [Fact]
    public void An_unknown_student_is_an_error()
    {
        var error = Assert.Throws<ArgumentException>(() => service.Enrol("ghost", Art));
        Assert.Equal("unknown student: ghost", error.Message);
    }

    [Fact]
    public void Refusals_come_in_the_order_of_the_rules()
    {
        AddStudent("low", 10);
        Assert.Equal("refused: needs 20 credits", service.Enrol("low", Algebra));
        AddStudent("nopre", 20);
        Assert.Equal("refused: needs MATH101", service.Enrol("nopre", Algebra));
        AddStudent("failed", 40);
        grades.ByStudent["failed"] = [new Grade("MATH101", 0.0)];
        Assert.Equal("refused: needs MATH101", service.Enrol("failed", Algebra));
        AddStudent("busy", 40);
        foreach (var course in new[] { "A1", "A2", "A3", "A4", "A5" })
        {
            enrolments.Add("busy", course);
        }
        Assert.Equal("refused: too many courses", service.Enrol("busy", Art));
        AddStudent("twice", 40);
        enrolments.Add("twice", "ART100");
        Assert.Equal("refused: already enrolled", service.Enrol("twice", Art));
    }

    [Fact]
    public void A_full_course_is_refused_last()
    {
        foreach (var id in new[] { "a", "b", "c" })
        {
            AddStudent(id, 40);
            grades.ByStudent[id] = [new Grade("MATH101", 0.7)];
        }
        Assert.Equal("enrolled", service.Enrol("a", Algebra));
        Assert.Equal("enrolled", service.Enrol("b", Algebra));
        Assert.Equal("refused: course full", service.Enrol("c", Algebra));
    }

    [Fact]
    public void A_refusal_records_nothing_and_tells_nobody()
    {
        AddStudent("low", 0);
        service.Enrol("low", Algebra);
        Assert.Empty(enrolments.CoursesOf("low"));
        Assert.Equal(0, enrolments.CountIn("MATH201"));
        Assert.Empty(mailbox.Mails);
    }

    [Fact]
    public void Courses_validate_themselves()
    {
        Assert.Equal("course code is required", Assert.Throws<ArgumentException>(() => new Course(" ", 1, 0)).Message);
        Assert.Throws<ArgumentException>(() => new Course("X", 0, 0));
        Assert.Throws<ArgumentException>(() => new Course("X", 1, -1));
    }

    // ---- specifications -------------------------------------------------------------

    [Fact]
    public void Specifications_combine_with_and_or_and_not()
    {
        var even = Specification.Of<int>(n => n % 2 == 0);
        var positive = Specification.Of<int>(n => n > 0);
        Assert.True(even.And(positive).IsSatisfiedBy(4));
        Assert.False(even.And(positive).IsSatisfiedBy(-4));
        Assert.True(even.Or(positive).IsSatisfiedBy(3));
        Assert.False(even.Or(positive).IsSatisfiedBy(-3));
        Assert.True(even.Not().IsSatisfiedBy(3));
        Assert.False(even.Not().IsSatisfiedBy(2));
        Assert.True(even.Not().And(positive.Not()).IsSatisfiedBy(-3));
    }

    [Fact]
    public void Each_rule_is_a_specification_on_its_own()
    {
        Assert.True(EnrolmentRules.HasCredits(20).IsSatisfiedBy(Candidate(20)));
        Assert.False(EnrolmentRules.HasCredits(20).IsSatisfiedBy(Candidate(19)));

        Grade[] transcript = [new("MATH101", 0.7), new("PHYS101", 0.0)];
        Assert.True(EnrolmentRules.Passed("MATH101").IsSatisfiedBy(Candidate(0, transcript)));
        Assert.False(EnrolmentRules.Passed("PHYS101").IsSatisfiedBy(Candidate(0, transcript)));
        Assert.False(EnrolmentRules.Passed("CHEM101").IsSatisfiedBy(Candidate(0, transcript)));

        Assert.True(EnrolmentRules.TakingFewerThan(2).IsSatisfiedBy(Candidate(0, courses: ["A"])));
        Assert.False(EnrolmentRules.TakingFewerThan(2).IsSatisfiedBy(Candidate(0, courses: ["A", "B"])));
        Assert.True(EnrolmentRules.EnrolledIn("A").IsSatisfiedBy(Candidate(0, courses: ["A"])));
        Assert.False(EnrolmentRules.EnrolledIn("B").IsSatisfiedBy(Candidate(0, courses: ["A"])));
    }

    [Fact]
    public void A_course_lists_its_requirements_in_order()
    {
        Assert.Equal(["needs 20 credits", "needs MATH101", "too many courses", "already enrolled"],
            EnrolmentRules.ForCourse(Algebra).Select(requirement => requirement.Reason));
        Assert.Equal(["needs 0 credits", "too many courses", "already enrolled"],
            EnrolmentRules.ForCourse(Art).Select(requirement => requirement.Reason));
        Assert.Equal(5, EnrolmentRules.MaxCourses);
    }

    // ---- anti-corruption layer ------------------------------------------------------

    [Fact]
    public void The_gradebook_is_translated_into_grade_points()
    {
        var gradebook = new LegacyGradebook();
        gradebook.Put("s1", "MATH101:B+;PHYS201:C;;broken;CHEM:Q;BIO:A+;ART:F-;HIST:D-;GEO:B-; LAT : A");
        var translated = new GradebookTranscripts(gradebook).Of("s1");
        Assert.Equal(["MATH101", "PHYS201", "BIO", "ART", "HIST", "GEO", "LAT"], translated.Select(grade => grade.Course));
        double[] expected = [3.3, 2.0, 4.0, 0.0, 0.7, 2.7, 4.0];
        for (var i = 0; i < expected.Length; i++)
        {
            Assert.Equal(expected[i], translated[i].Points, 9);
        }
        Assert.Empty(new GradebookTranscripts(gradebook).Of("nobody"));
    }

    [Fact]
    public void The_composition_root_wires_the_real_adapters()
    {
        var gradebook = new LegacyGradebook();
        var root = App.EnrolmentService(students, enrolments, gradebook);
        students.Add(new Student("s9", "Rui", 25));
        gradebook.Put("s9", "MATH101:D");
        Assert.Equal("enrolled", root.Enrol("s9", Algebra));
        students.Add(new Student("s8", "Eva", 25));
        gradebook.Put("s8", "MATH101:F");
        Assert.Equal("refused: needs MATH101", root.Enrol("s8", Algebra));
    }

    // ---- structure ------------------------------------------------------------------

    [Fact]
    public void Structure_the_ports_are_interfaces_and_the_service_holds_only_them()
    {
        Type[] ports = [typeof(IStudents), typeof(IEnrolments), typeof(ITranscripts), typeof(INotifier)];
        Assert.All(ports, port => Assert.True(port.IsInterface && port.Namespace == "Dojo.Domain", $"{port.Name} must be an interface (a port) in Dojo.Domain"));
        Assert.True(typeof(ISpecification<>).IsInterface);
        var fields = InstanceFieldTypes(typeof(EnrolmentService));
        Assert.True(fields.Count == 4, $"EnrolmentService should hold its four ports and nothing else; it has {fields.Count} fields");
        Assert.Equal(ports.ToHashSet(), fields.ToHashSet());
    }

    [Fact]
    public void Structure_the_rules_live_in_specifications_not_in_the_service()
    {
        var code = Code("Domain/EnrolmentService.cs");
        foreach (var detail in new[] { "credits", "points", "static ", "new InMemory", "new GradebookTranscripts" })
        {
            Assert.False(code.Contains(detail, StringComparison.OrdinalIgnoreCase), $"EnrolmentService should not mention {detail.Trim()}: the rules live in EnrolmentRules");
        }
    }

    [Fact]
    public void Structure_the_domain_depends_on_nothing_outside_it()
    {
        var domain = SourceFiles().Where(file => file.StartsWith("Domain/")).ToList();
        Assert.True(domain.Count >= 4, "expected the model, the specification, the rules, the ports and the service in Domain/");
        foreach (var file in domain)
        {
            var code = Code(file);
            foreach (var forbidden in new[] { "Dojo.Adapters", "Dojo.Legacy", "LegacyGradebook", "InMemory", "Console." })
            {
                Assert.False(code.Contains(forbidden), $"{file} should not mention {forbidden}");
            }
        }
        foreach (var file in SourceFiles().Where(file => !file.StartsWith("Adapters/") && !file.StartsWith("Legacy/") && file != "App.cs"))
        {
            Assert.False(Code(file).Contains("LegacyGradebook"), $"{file}: only the adapters and App may know the gradebook");
        }
    }
}
