using Xunit;

namespace Dojo.Tests;

/// <summary>
/// These tests describe the design you are refactoring towards, so the project does not
/// compile until IChannel and its implementations exist (see README.md).
/// </summary>
public class NotifierTests
{
    private sealed class FixedClock : TimeProvider
    {
        public override DateTimeOffset GetUtcNow() => new(2026, 5, 1, 9, 0, 0, TimeSpan.Zero);
    }

    private sealed class Operator(List<string> sent) : LegacySmsGateway
    {
        public override bool SendSms(string digits, string body)
        {
            sent.Add($"{digits}:{body}");
            return true;
        }
    }

    private sealed class Mailbox(List<string> mails) : IMailer
    {
        public void Send(string address, string subject, string body) => mails.Add($"{address}|{subject}|{body}");
    }

    private sealed class ListChannel : IChannel
    {
        public List<Message> Delivered { get; } = [];

        public void Deliver(Message message) => Delivered.Add(message);
    }

    [Fact]
    public void The_sms_channel_adapts_the_operator_library()
    {
        var sent = new List<string>();
        new SmsChannel(new Operator(sent)).Deliver(new Message("sms", "+351 912 345 678", "Your code is 1234"));
        Assert.Equal(["351912345678:Your code is 1234"], sent);
    }

    [Fact]
    public void The_notifier_routes_by_channel()
    {
        var mails = new List<string>();
        var notifier = new Notifier(new Dictionary<string, IChannel> { ["email"] = new EmailChannel(new Mailbox(mails)) });

        notifier.Send(new Message("email", "ana@example.com", "Order shipped\nIt arrives Friday."));
        Assert.Equal(["ana@example.com|Order shipped|It arrives Friday."], mails);
        Assert.ThrowsAny<ArgumentException>(() => notifier.Send(new Message("fax", "x", "y")));
    }

    [Fact]
    public void Duplicates_are_dropped_by_a_decorator()
    {
        var inner = new ListChannel();
        IChannel channel = new DeduplicatingChannel(inner, new FixedClock(), TimeSpan.FromMinutes(10));
        var message = new Message("push", "device-1", "Hello");
        channel.Deliver(message);
        channel.Deliver(message with { });
        Assert.Equal([message], inner.Delivered);
    }
}
