using Xunit;

namespace Dojo.Tests;

/// <summary>
/// Characterisation tests: they pin today's behaviour of Dispatcher, so they pass before and
/// after the refactoring. Keep them green after every small step.
/// </summary>
public class DispatcherTests
{
    private readonly Dispatcher dispatcher = new();

    [Fact]
    public void Email_goes_out_at_any_hour_for_free()
    {
        Assert.True(dispatcher.Send("email", "ana", "Your invoice is ready", 23));
        Assert.Equal(["EMAIL ana: Your invoice is ready"], dispatcher.Sent());
        Assert.Equal(0, dispatcher.CostCents());
    }

    [Fact]
    public void Sms_and_push_wait_for_the_morning()
    {
        Assert.False(dispatcher.Send("sms", "bo", "Code 1234", 23));
        Assert.False(dispatcher.Send("push", "bo", "New message", 6));
        Assert.Equal(["SMS bo: Code 1234", "PUSH bo: New message"], dispatcher.Held());
        Assert.Equal(0, dispatcher.ReleaseHeld(5));
        Assert.Equal(2, dispatcher.ReleaseHeld(9));
        Assert.Equal(["SMS bo: Code 1234", "PUSH bo: New message"], dispatcher.Sent());
        Assert.Equal(6, dispatcher.CostCents());
    }

    [Fact]
    public void Unknown_channels_are_refused()
    {
        var error = Assert.Throws<ArgumentException>(() => dispatcher.Send("fax", "cy", "hi", 10));
        Assert.Equal("unknown channel: fax", error.Message);
    }
}
