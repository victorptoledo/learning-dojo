using System.Text.RegularExpressions;
using Xunit;
using static Dojo.Tests.GradingSupport;

namespace Dojo.Tests;

public class NotifierGradingTests
{
    /// <summary>A clock the test moves by hand.</summary>
    private sealed class HandClock : TimeProvider
    {
        private DateTimeOffset now = new(2026, 5, 1, 9, 0, 0, TimeSpan.Zero);

        public void Advance(TimeSpan by) => now += by;

        public override DateTimeOffset GetUtcNow() => now;
    }

    private sealed class RecordingOperator : LegacySmsGateway
    {
        public List<string> Sent { get; } = [];

        public bool Up { get; set; } = true;

        public override bool SendSms(string digits, string body)
        {
            Sent.Add($"{digits}:{body}");
            return Up && base.SendSms(digits, body);
        }
    }

    private sealed class Mailbox(Func<string, string, string, string> show) : IMailer
    {
        public List<string> Mails { get; } = [];

        public void Send(string address, string subject, string body) => Mails.Add(show(address, subject, body));
    }

    private sealed class FnChannel(Action<Message> deliver) : IChannel
    {
        public void Deliver(Message message) => deliver(message);
    }

    [Fact]
    public void Sms_numbers_are_cleaned_and_long_texts_cut()
    {
        var operatorLibrary = new RecordingOperator();
        var sms = new SmsChannel(operatorLibrary);
        sms.Deliver(new Message("sms", "+44 20 7946 0000", new string('a', 160)));
        sms.Deliver(new Message("sms", "351912345678", new string('b', 161)));
        Assert.Equal(["442079460000:" + new string('a', 160), "351912345678:" + new string('b', 157) + "..."], operatorLibrary.Sent);
    }

    [Fact]
    public void A_failed_sms_becomes_an_exception()
    {
        var operatorLibrary = new RecordingOperator { Up = false };
        var error = Assert.Throws<DeliveryException>(() => new SmsChannel(operatorLibrary).Deliver(new Message("sms", "+1 555", "hi")));
        Assert.Equal("sms to +1 555 failed", error.Message);
    }

    [Fact]
    public void Email_splits_subject_and_body()
    {
        var mailbox = new Mailbox((address, subject, body) => $"{address}|{subject}|{body}");
        var email = new EmailChannel(mailbox);
        email.Deliver(new Message("email", "a@x.org", "Only a subject"));
        email.Deliver(new Message("email", "b@x.org", "Subject\nline one\nline two"));
        Assert.Equal(["a@x.org|Only a subject|", "b@x.org|Subject|line one\nline two"], mailbox.Mails);
    }

    [Fact]
    public void Duplicates_are_dropped_only_inside_the_window()
    {
        var clock = new HandClock();
        var delivered = new List<Message>();
        var channel = new DeduplicatingChannel(new FnChannel(delivered.Add), clock, TimeSpan.FromMinutes(10));
        var hello = new Message("push", "dev-1", "hello");
        channel.Deliver(hello);
        clock.Advance(TimeSpan.FromMinutes(9));
        channel.Deliver(hello);
        channel.Deliver(new Message("push", "dev-2", "hello"));
        channel.Deliver(new Message("push", "dev-1", "hello again"));
        clock.Advance(TimeSpan.FromMinutes(1));
        channel.Deliver(hello);
        Assert.Equal([hello, new Message("push", "dev-2", "hello"), new Message("push", "dev-1", "hello again"), hello], delivered);
        Assert.ThrowsAny<ArgumentException>(() => new DeduplicatingChannel(new FnChannel(delivered.Add), clock, TimeSpan.Zero));
    }

    [Fact]
    public void A_failed_delivery_is_not_remembered()
    {
        var clock = new HandClock();
        var attempts = 0;
        var channel = new DeduplicatingChannel(new FnChannel(_ =>
        {
            if (attempts++ == 0) throw new DeliveryException("down");
        }), clock, TimeSpan.FromMinutes(10));
        var message = new Message("sms", "1", "x");
        Assert.Throws<DeliveryException>(() => channel.Deliver(message));
        channel.Deliver(message);
        channel.Deliver(message);
        Assert.Equal(2, attempts);
    }

    [Fact]
    public void New_channels_plug_in_without_changing_the_notifier()
    {
        var pushed = new List<Message>();
        var notifier = new Notifier(new Dictionary<string, IChannel> { ["push"] = new FnChannel(pushed.Add) });
        notifier.Send(new Message("push", "dev", "hi"));
        Assert.Equal([new Message("push", "dev", "hi")], pushed);
        Assert.Equal(["push"], notifier.Channels);
        var error = Assert.ThrowsAny<ArgumentException>(() => notifier.Send(new Message("sms", "1", "x")));
        Assert.Equal("unknown channel: sms", error.Message);
    }

    [Fact]
    public void The_standard_wiring_behaves_like_the_old_notifier()
    {
        var clock = new HandClock();
        var operatorLibrary = new RecordingOperator();
        var mailbox = new Mailbox((address, subject, _) => $"{address}|{subject}");
        var notifier = Notifier.Standard(operatorLibrary, mailbox, clock);
        Assert.Equal(["email", "sms"], notifier.Channels);
        var sms = new Message("sms", "+351 91", "code 1");
        notifier.Send(sms);
        notifier.Send(sms);
        notifier.Send(new Message("email", "a@x.org", "code 1"));
        notifier.Send(new Message("email", "a@x.org", "code 1"));
        clock.Advance(TimeSpan.FromMinutes(10));
        notifier.Send(sms);
        Assert.Equal(["35191:code 1", "35191:code 1"], operatorLibrary.Sent);
        Assert.Equal(["a@x.org|code 1"], mailbox.Mails);
    }

    [Fact]
    public void Structure_routing_sending_and_suppressing_live_in_separate_classes()
    {
        Assert.True(typeof(IChannel).IsInterface, "IChannel must be an interface");
        foreach (var type in new[] { typeof(SmsChannel), typeof(EmailChannel), typeof(DeduplicatingChannel) })
        {
            Assert.True(typeof(IChannel).IsAssignableFrom(type), $"{type.Name} must implement IChannel");
        }
        var fields = InstanceFieldTypes(typeof(Notifier));
        Assert.True(
            fields.Count == 1 && typeof(IReadOnlyDictionary<string, IChannel>).IsAssignableFrom(fields[0]),
            "Notifier should hold only its channels");
        var notifier = TypeBody(Code("Notifier.cs"), "Notifier");
        foreach (var forbidden in new[] { @"\bswitch\b", @"==\s*""", @"\.Equals\(", @"\bGetUtcNow\b", @"\bDateTime", @"SendSms\(", @"\.Send\(" })
        {
            Assert.False(Regex.IsMatch(notifier, forbidden), $"Notifier should only look the channel up; found {forbidden}");
        }
        Assert.Contains(typeof(IChannel), InstanceFieldTypes(typeof(DeduplicatingChannel)));
        foreach (var file in SourceFiles())
        {
            if (file != "SmsChannel.cs" && file != "Libraries.cs")
            {
                Assert.False(Code(file).Contains("SendSms("), $"only SmsChannel may call the operator library: {file}");
            }
        }
    }
}
