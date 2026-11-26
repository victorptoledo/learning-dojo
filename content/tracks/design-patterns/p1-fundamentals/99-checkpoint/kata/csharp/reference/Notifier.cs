using System.Collections.Frozen;

namespace Dojo;

/// <summary>Routes each message to the channel named in it. Channels arrive from outside.</summary>
public class Notifier(IReadOnlyDictionary<string, IChannel> channels)
{
    private readonly FrozenDictionary<string, IChannel> channels = channels.ToFrozenDictionary(StringComparer.Ordinal);

    /// <summary>The production wiring: SMS and email, each suppressing duplicates for ten minutes.</summary>
    public static Notifier Standard(LegacySmsGateway operatorLibrary, IMailer mailer, TimeProvider clock)
    {
        var window = TimeSpan.FromMinutes(10);
        return new Notifier(new Dictionary<string, IChannel>
        {
            ["sms"] = new DeduplicatingChannel(new SmsChannel(operatorLibrary), clock, window),
            ["email"] = new DeduplicatingChannel(new EmailChannel(mailer), clock, window),
        });
    }

    public void Send(Message message)
    {
        if (!channels.TryGetValue(message.Channel, out var channel))
        {
            throw new ArgumentException($"unknown channel: {message.Channel}");
        }
        channel.Deliver(message);
    }

    public IReadOnlyList<string> Channels => [.. channels.Keys.Order(StringComparer.Ordinal)];
}
