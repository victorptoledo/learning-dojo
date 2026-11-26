using Dojo.Domain;

namespace Dojo.Adapters;

public sealed class ConsoleNotifier : INotifier
{
    public void Send(Student student, string message) => Console.WriteLine($"MAIL {student.Name}: {message}");
}
