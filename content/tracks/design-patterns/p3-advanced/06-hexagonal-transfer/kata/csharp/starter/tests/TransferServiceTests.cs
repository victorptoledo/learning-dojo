using Dojo.Adapters;
using Dojo.Domain;
using Dojo.Legacy;
using Xunit;

namespace Dojo.Tests;

/// <summary>
/// These tests describe the design you are refactoring towards, so the project does not compile
/// until the ports and adapters exist (see README.md).
/// </summary>
public class TransferServiceTests
{
    private sealed class OneToOne : IExchangeRates
    {
        public decimal Rate(string from, string to) => 1m;
    }

    private sealed class ListLog : ITransferLog
    {
        public List<Transfer> Transfers { get; } = [];

        public void Record(Transfer transfer) => Transfers.Add(transfer);
    }

    [Fact]
    public void Money_moves_between_accounts_in_the_same_currency()
    {
        var bank = new InMemoryBank();
        bank.Open(new Account("a", "EUR", 10_000));
        bank.Open(new Account("b", "EUR", 0));
        var log = new ListLog();
        var service = new TransferService(bank, new OneToOne(), bank, log);

        service.Transfer("a", "b", 2_500);

        Assert.Equal(7_500, bank.Find("a")!.BalanceCents);
        Assert.Equal(2_500, bank.Find("b")!.BalanceCents);
        Assert.Single(log.Transfers);
    }

    [Fact]
    public void The_legacy_feed_hides_behind_an_anti_corruption_layer()
    {
        Assert.Equal(1.0842m, new LegacyFxRates(new LegacyFxFeed()).Rate("EUR", "USD"));
    }

    [Fact]
    public void A_failed_transfer_changes_nothing()
    {
        var bank = new InMemoryBank();
        bank.Open(new Account("a", "EUR", 10_000));
        var service = new TransferService(bank, new OneToOne(), bank, new ListLog());
        Assert.ThrowsAny<ArgumentException>(() => service.Transfer("a", "nobody", 100));
        Assert.Equal(10_000, bank.Find("a")!.BalanceCents);
    }
}
