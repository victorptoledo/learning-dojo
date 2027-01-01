namespace Dojo;

/// <summary>The current time, which the tests can move forward. Written for you.</summary>
public sealed class Ticker
{
    public DateTimeOffset Now { get; private set; } = new(2026, 6, 1, 9, 0, 0, TimeSpan.Zero);

    public void Advance(TimeSpan duration) => Now += duration;
}
