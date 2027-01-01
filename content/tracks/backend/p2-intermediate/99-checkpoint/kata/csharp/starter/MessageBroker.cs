namespace Dojo;

/// <summary>Kafka, RabbitMQ, SQS... Publishing can fail.</summary>
public interface IMessageBroker
{
    /// <summary>Publishes a message, or throws BrokerUnavailableException.</summary>
    Task PublishAsync(Message message);
}

public sealed record Message(string EventId, string Type, string Payload);

public sealed class BrokerUnavailableException() : Exception("broker unavailable");

/// <summary>Remembers what it published, and fails the next FailuresLeft times. Written for you.</summary>
public sealed class FakeBroker : IMessageBroker
{
    private readonly List<Message> published = [];

    public int FailuresLeft { get; set; }

    public IReadOnlyList<Message> Published => published;

    public async Task PublishAsync(Message message)
    {
        await Task.Yield();
        if (FailuresLeft > 0)
        {
            FailuresLeft--;
            throw new BrokerUnavailableException();
        }

        published.Add(message);
    }
}
