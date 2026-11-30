namespace Dojo;

/// <summary>
/// Naive: the channels are strategies now, but the hub kept the duplicate suppression for
/// itself instead of decorating the channels. The structure tests must catch it.
/// </summary>
public class Notifier(IReadOnlyDictionary<string, IChannel> channels, TimeProvider? clock = null)
{
    private readonly Dictionary<string, IChannel> channels = new(channels);
    private readonly Dictionary<Message, DateTimeOffset> lastSent = [];

    public static Notifier Standard(LegacySmsGateway operatorLibrary, IMailer mailer, TimeProvider clock) =>
        new(new Dictionary<string, IChannel> { ["sms"] = new SmsChannel(operatorLibrary), ["email"] = new EmailChannel(mailer) }, clock);

    public void Send(Message message)
    {
        if (!channels.TryGetValue(message.Channel, out var channel))
        {
            throw new ArgumentException($"unknown channel: {message.Channel}");
        }
        if (clock is not null && lastSent.TryGetValue(message, out var last) && clock.GetUtcNow() - last < TimeSpan.FromMinutes(10))
        {
            return;
        }
        channel.Deliver(message);
        if (clock is not null)
        {
            lastSent[message] = clock.GetUtcNow();
        }
    }

    public IReadOnlyList<string> Channels => [.. channels.Keys.Order(StringComparer.Ordinal)];
}
