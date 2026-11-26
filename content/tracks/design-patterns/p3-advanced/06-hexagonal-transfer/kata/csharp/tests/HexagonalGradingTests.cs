using Dojo.Adapters;
using Dojo.Domain;
using Dojo.Legacy;
using Xunit;
using static Dojo.Tests.GradingSupport;

namespace Dojo.Tests;

public class HexagonalGradingTests
{
    private readonly InMemoryBank bank = new();
    private readonly Log log = new();

    private sealed class Log : ITransferLog
    {
        public List<Transfer> Transfers { get; } = [];

        public void Record(Transfer transfer) => Transfers.Add(transfer);
    }

    private sealed class FnRates(Func<string, string, decimal> rate) : IExchangeRates
    {
        public decimal Rate(string from, string to) => rate(from, to);
    }

    private sealed class FailsOnSecondSave(InMemoryBank bank) : IAccounts
    {
        private int saves;

        public Account? Find(string id) => bank.Find(id);

        public void Save(Account account)
        {
            if (++saves == 2) throw new IOException("disk full");
            bank.Save(account);
        }
    }

    private TransferService Service() => new(bank, new LegacyFxRates(new LegacyFxFeed()), bank, log);

    private long Balance(string id) => bank.Find(id)!.BalanceCents;

    private void Open(string id, string currency, long cents) => bank.Open(new Account(id, currency, cents));

    [Fact]
    public void Transfers_convert_with_the_rate_of_the_feed()
    {
        Open("eur", "EUR", 50_000);
        Open("usd", "USD", 0);
        var transfer = Service().Transfer("eur", "usd", 10_000);
        Assert.Equal(new Transfer("eur", "usd", 10_000, 10_842, 1.0842m), transfer);
        Assert.Equal((40_000L, 10_842L), (Balance("eur"), Balance("usd")));
        Assert.Equal([transfer], log.Transfers);
    }

    [Fact]
    public void The_anti_corruption_layer_inverts_one_way_pairs_and_translates_errors()
    {
        var rates = new LegacyFxRates(new LegacyFxFeed());
        Assert.Equal(1.1650m, rates.Rate("GBP", "EUR"));
        Assert.Equal(0.922339m, rates.Rate("USD", "EUR"));
        Assert.Equal(0.858369m, rates.Rate("EUR", "GBP"));
        Assert.Throws<RateUnavailableException>(() => rates.Rate("EUR", "JPY"));
    }

    [Fact]
    public void The_inverse_rate_brings_the_money_back()
    {
        Open("usd", "USD", 10_842);
        Open("eur", "EUR", 0);
        Service().Transfer("usd", "eur", 10_842);
        Assert.Equal(10_000, Balance("eur"));
    }

    [Fact]
    public void Same_currency_transfers_never_ask_for_a_rate()
    {
        Open("a", "EUR", 1_000);
        Open("b", "EUR", 0);
        var noRates = new FnRates((_, _) => throw new InvalidOperationException("no rate needed for EUR to EUR"));
        new TransferService(bank, noRates, bank, log).Transfer("a", "b", 999);
        Assert.Equal((1L, 999L), (Balance("a"), Balance("b")));
    }

    [Fact]
    public void A_failed_transfer_leaves_every_balance_alone()
    {
        Open("eur", "EUR", 1_000);
        Open("jpy", "JPY", 0);
        Open("eur2", "EUR", 0);
        Assert.Throws<RateUnavailableException>(() => Service().Transfer("eur", "jpy", 100));
        Assert.Throws<InsufficientFundsException>(() => Service().Transfer("eur", "eur2", 5_000));
        Assert.Equal("unknown account: ghost", Assert.ThrowsAny<ArgumentException>(() => Service().Transfer("eur", "ghost", 100)).Message);
        Assert.ThrowsAny<ArgumentException>(() => Service().Transfer("eur", "eur", 100));
        Assert.ThrowsAny<ArgumentException>(() => Service().Transfer("eur", "jpy", 0));
        Assert.Equal((1_000L, 0L, 0L), (Balance("eur"), Balance("jpy"), Balance("eur2")));
        Assert.Empty(log.Transfers);
    }

    [Fact]
    public void The_unit_of_work_rolls_back_a_half_written_transfer()
    {
        Open("a", "EUR", 1_000);
        Open("b", "EUR", 0);
        var service = new TransferService(new FailsOnSecondSave(bank), new FnRates((_, _) => 1m), bank, log);
        Assert.Throws<IOException>(() => service.Transfer("a", "b", 400));
        Assert.Equal(1_000, Balance("a"));
        Assert.Equal(0, Balance("b"));
        Assert.Empty(log.Transfers);
    }

    [Fact]
    public void The_composition_root_wires_the_real_adapters()
    {
        Open("eur", "EUR", 100);
        Open("usd", "USD", 0);
        var transfer = App.TransferService(bank, new LegacyFxFeed()).Transfer("eur", "usd", 100);
        Assert.Equal(108, transfer.CreditedCents);
        Assert.Equal(108, Balance("usd"));
    }

    [Fact]
    public void Accounts_are_values()
    {
        Assert.True(IsRecord(typeof(Account)), "Account should be a record");
        var account = new Account("x", "EUR", 100);
        Assert.Equal(new Account("x", "EUR", 40), account.Withdraw(60));
        Assert.Equal(new Account("x", "EUR", 100), account);
        Assert.Throws<InsufficientFundsException>(() => account.Withdraw(101));
    }

    [Fact]
    public void Structure_the_service_depends_on_ports_only()
    {
        Type[] ports = [typeof(IAccounts), typeof(IExchangeRates), typeof(ITransactions), typeof(ITransferLog)];
        Assert.All(ports, port => Assert.True(port.IsInterface && port.Namespace == "Dojo.Domain", $"{port.Name} must be an interface (a port) in Dojo.Domain"));
        Assert.Equal(ports.ToHashSet(), InstanceFieldTypes(typeof(TransferService)).ToHashSet());
        Assert.Equal(4, InstanceFieldTypes(typeof(TransferService)).Count);
        Assert.True(typeof(IAccounts).IsAssignableFrom(typeof(InMemoryBank)) && typeof(ITransactions).IsAssignableFrom(typeof(InMemoryBank)));
        Assert.True(typeof(IExchangeRates).IsAssignableFrom(typeof(LegacyFxRates)));
    }

    [Fact]
    public void Structure_the_domain_knows_no_adapter_and_no_legacy_code()
    {
        var domain = SourceFiles().Where(file => file.StartsWith("Domain/")).ToList();
        Assert.True(domain.Count >= 4, "expected the model, the ports and the service in Domain/");
        foreach (var file in domain)
        {
            var code = Code(file);
            foreach (var forbidden in new[] { "Dojo.Adapters", "Dojo.Legacy", "InMemoryBank", "LegacyFxFeed", "Console." })
            {
                Assert.False(code.Contains(forbidden), $"{file} must not depend on the adapters, the legacy feed or the console; found {forbidden}");
            }
        }
        foreach (var file in SourceFiles().Where(file => !file.StartsWith("Adapters/") && !file.StartsWith("Legacy/") && file != "App.cs"))
        {
            Assert.False(Code(file).Contains("LegacyFxFeed"), $"{file}: only the adapters and App may know the feed");
        }
    }
}
