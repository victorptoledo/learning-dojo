namespace Dojo;

/// <summary>One way of reaching people: the strategy the notifier picks by name.</summary>
public interface IChannel
{
    /// <summary>Delivers the message or throws <see cref="DeliveryException"/>.</summary>
    void Deliver(Message message);
}
