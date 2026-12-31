namespace Dojo.Library.Adapters;

/// <summary>Messages to members, on the console.</summary>
public static class ConsoleNotifier
{
    public static void Send(string memberId, string message) => Console.WriteLine($"to {memberId}: {message}");
}
