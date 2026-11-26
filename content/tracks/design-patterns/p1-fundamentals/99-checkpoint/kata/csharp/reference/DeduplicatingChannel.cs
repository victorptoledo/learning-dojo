namespace Dojo;

/// <summary>
/// Decorator: drops a message equal to one delivered less than the window ago. Only
/// successful deliveries count, so a failed send can be retried at once.
/// </summary>
public sealed class DeduplicatingChannel : IChannel
{
    private readonly IChannel inner;
    private readonly TimeProvider clock;
    private readonly TimeSpan window;
    private readonly Dictionary<Message, DateTimeOffset> lastDelivered = [];

    public DeduplicatingChannel(IChannel inner, TimeProvider clock, TimeSpan window)
    {
        if (window <= TimeSpan.Zero)
        {
            throw new ArgumentException("window must be positive", nameof(window));
        }
        (this.inner, this.clock, this.window) = (inner, clock, window);
    }

    public void Deliver(Message message)
    {
        var now = clock.GetUtcNow();
        if (lastDelivered.TryGetValue(message, out var last) && now - last < window)
        {
            return;
        }
        inner.Deliver(message);
        lastDelivered[message] = now;
    }
}
