namespace Dojo;

/// <summary>Works, but keeps the held messages and their channels in two parallel lists.</summary>
public sealed class Dispatcher
{
    private const int QuietFrom = 22;
    private const int QuietUntil = 7;

    private readonly List<string> sent = [];
    private readonly List<string> held = [];
    private readonly List<Channel> heldChannels = [];
    private long costCents;

    /// <summary>Sends now, or holds an SMS or push during quiet hours. Returns whether it was sent.</summary>
    public bool Send(string channelName, string user, string? text, int hour)
    {
        var channel = Channel.Parse(channelName);
        if (string.IsNullOrWhiteSpace(text)) throw new ArgumentException("text is required");
        CheckHour(hour);
        var message = channel.Format(user, text);
        if (channel.WaitsForQuietHours() && IsQuiet(hour))
        {
            held.Add(message);
            heldChannels.Add(channel);
            return false;
        }
        Deliver(channel, message);
        return true;
    }

    /// <summary>Outside quiet hours, sends everything held, in order. Returns how many were sent.</summary>
    public int ReleaseHeld(int hour)
    {
        CheckHour(hour);
        if (IsQuiet(hour)) return 0;
        var released = held.Count;
        for (var i = 0; i < released; i++)
        {
            Deliver(heldChannels[i], held[i]);
        }
        held.Clear();
        heldChannels.Clear();
        return released;
    }

    public IReadOnlyList<string> Sent() => [.. sent];

    public IReadOnlyList<string> Held() => [.. held];

    public long CostCents() => costCents;

    private void Deliver(Channel channel, string message)
    {
        sent.Add(message);
        costCents += channel.CostCents();
    }

    private static bool IsQuiet(int hour) => hour >= QuietFrom || hour < QuietUntil;

    private static void CheckHour(int hour)
    {
        if (hour is < 0 or > 23) throw new ArgumentException("hour must be 0-23");
    }
}
