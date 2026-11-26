namespace Dojo.Domain;

/// <summary>The application service: the use case "transfer money", in terms of its ports only.</summary>
public class TransferService(IAccounts accounts, IExchangeRates rates, ITransactions transactions, ITransferLog log)
{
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
