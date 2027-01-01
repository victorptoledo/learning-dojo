using Dojo.Library.Domain;

namespace Dojo.Library.Adapters;

/// <summary>Driven adapter: messages to members, on the console.</summary>
public sealed class ConsoleNotifier : INotifier
{
    public void Send(string memberId, string message) => Console.WriteLine($"to {memberId}: {message}");
}
