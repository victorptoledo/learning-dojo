using Dojo.Adapters;
using Dojo.Legacy;

namespace Dojo.Domain;

/// <summary>
/// Naive: the use case works through its ports, but a handy constructor wires the real adapters
/// itself, so the domain now depends on them. The structure tests must catch it.
/// </summary>
public class TransferService(IAccounts accounts, IExchangeRates rates, ITransactions transactions, ITransferLog log)
{
    public TransferService(InMemoryBank bank, LegacyFxFeed feed) : this(bank, new LegacyFxRates(feed), bank, new ConsoleTransferLog())
    {
    }

    public Transfer Transfer(string fromId, string toId, long cents)
    {
        if (cents <= 0)
        {
            throw new ArgumentException("amount must be positive");
        }
        if (fromId == toId)
        {
            throw new ArgumentException("cannot transfer to the same account");
        }
        var transfer = transactions.InTransaction(() =>
        {
            var from = Load(fromId);
            var to = Load(toId);
            var rate = from.Currency == to.Currency ? 1m : rates.Rate(from.Currency, to.Currency);
            var credited = (long)Math.Round(rate * cents, MidpointRounding.ToEven);
            accounts.Save(from.Withdraw(cents));
            accounts.Save(to.Deposit(credited));
            return new Transfer(fromId, toId, cents, credited, rate);
        });
        log.Record(transfer);
        return transfer;
    }

    private Account Load(string id) => accounts.Find(id) ?? throw new ArgumentException($"unknown account: {id}");
}
