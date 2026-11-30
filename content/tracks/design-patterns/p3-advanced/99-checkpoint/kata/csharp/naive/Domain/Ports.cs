namespace Dojo.Domain;

/// <summary>Driven port: where students are kept.</summary>
public interface IStudents
{
    Student? Find(string id);
}

/// <summary>Driven port: who takes which course.</summary>
public interface IEnrolments
{
    IReadOnlyList<string> CoursesOf(string studentId);

    int CountIn(string course);

    void Add(string studentId, string course);
}

/// <summary>Driven port: a student's grades, in the domain's terms.</summary>
public interface ITranscripts
{
    IReadOnlyList<Grade> Of(string studentId);
}

/// <summary>Driven port: tells a student something.</summary>
public interface INotifier
{
    void Send(Student student, string message);
}
