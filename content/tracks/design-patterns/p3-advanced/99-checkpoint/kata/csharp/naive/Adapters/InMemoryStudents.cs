using Dojo.Domain;

namespace Dojo.Adapters;

public sealed class InMemoryStudents : IStudents
{
    private readonly Dictionary<string, Student> byId = [];

    public void Add(Student student)
    {
        if (!byId.TryAdd(student.Id, student))
        {
            throw new ArgumentException($"student already exists: {student.Id}");
        }
    }

    public Student? Find(string id) => byId.GetValueOrDefault(id);
}
