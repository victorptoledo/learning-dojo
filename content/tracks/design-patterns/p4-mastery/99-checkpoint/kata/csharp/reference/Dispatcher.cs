namespace Dojo;

/// <summary>Sends notifications now, or holds the ones that wait for the end of quiet hours.</summary>
public sealed class Dispatcher
{
    private const int QuietFrom = 22;
    private const int QuietUntil = 7;

    private sealed record Message(Channel Channel, string Text);

    private readonly List<string> sent = [];
    private readonly List<Message> held = [];
    private long costCents;

    /// <summary>Sends now, or holds an SMS or push during quiet hours. Returns whether it was sent.</summary>
    public bool Send(string channelName, string user, string? text, int hour)
    {
        var channel = Channel.Parse(channelName);
        if (string.IsNullOrWhiteSpace(text)) throw new ArgumentException("text is required");
        CheckHour(hour);
        var message = new Message(channel, channel.Format(user, text));
        if (channel.WaitsForQuietHours() && IsQuiet(hour))
        {
            held.Add(message);
            return false;
        }
        Deliver(message);
        return true;
    }

    /// <summary>Outside quiet hours, sends everything held, in order. Returns how many were sent.</summary>
    public int ReleaseHeld(int hour)
    {
        CheckHour(hour);
        if (IsQuiet(hour)) return 0;
        var released = held.Count;
        held.ForEach(Deliver);
        held.Clear();
        return released;
    }

    public IReadOnlyList<string> Sent() => [.. sent];

    public IReadOnlyList<string> Held() => [.. held.Select(message => message.Text)];

    public long CostCents() => costCents;

    private void Deliver(Message message)
    {
        sent.Add(message.Text);
        costCents += message.Channel.CostCents();
    }

    private static bool IsQuiet(int hour) => hour >= QuietFrom || hour < QuietUntil;

    private static void CheckHour(int hour)
    {
        if (hour is < 0 or > 23) throw new ArgumentException("hour must be 0-23");
    }
}
