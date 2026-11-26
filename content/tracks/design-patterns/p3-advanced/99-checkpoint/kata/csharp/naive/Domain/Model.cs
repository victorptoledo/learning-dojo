namespace Dojo.Domain;

public sealed record Student(string Id, string Name, int Credits);

/// <summary>A course offering; <c>Prerequisite</c> is a course code, or null when there is none.</summary>
public sealed record Course
{
    public Course(string code, int capacity, int minCredits, string? prerequisite = null)
    {
        if (string.IsNullOrWhiteSpace(code))
        {
            throw new ArgumentException("course code is required");
        }
        if (capacity < 1)
        {
            throw new ArgumentException("capacity must be at least 1");
        }
        if (minCredits < 0)
        {
            throw new ArgumentException("credits cannot be negative");
        }
        Code = code;
        Capacity = capacity;
        MinCredits = minCredits;
        Prerequisite = prerequisite;
    }

    public string Code { get; }
    public int Capacity { get; }
    public int MinCredits { get; }
    public string? Prerequisite { get; }
}

/// <summary>One line of a transcript, in grade points: A is 4.0, F is 0.0.</summary>
public sealed record Grade(string Course, double Points);

/// <summary>What the enrolment rules look at: the student, their grades and their current courses.</summary>
public sealed record Applicant(Student Student, IReadOnlyList<Grade> Transcript, IReadOnlyList<string> Enrolments);
