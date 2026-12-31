using Dojo.Library.Domain;
using Dojo.Library;
using Xunit;

namespace Dojo.Tests;

public class LibraryTest
{
    private sealed class FirstOfMarch : TimeProvider
    {
        public override DateTimeOffset GetUtcNow() => new(2026, 3, 1, 10, 0, 0, TimeSpan.Zero);
    }

    private sealed class Outbox : INotifier
    {
        public List<string> Sent { get; } = [];

        public void Send(string memberId, string message) => Sent.Add($"{memberId}: {message}");
    }

    [Fact]
    public void ALoanIsDueInTwoWeeksAndTheMemberIsTold()
    {
        var outbox = new Outbox();
        var library = App.Create(new FirstOfMarch(), outbox);
        library.Books.Add(new Book("978-0", "Domain-Driven Design"));
        Assert.Equal(new DateOnly(2026, 3, 15), library.BorrowBook.Borrow("ada", "978-0").DueOn);
        Assert.Equal(["ada: Due back on 2026-03-15"], outbox.Sent);
    }
}
