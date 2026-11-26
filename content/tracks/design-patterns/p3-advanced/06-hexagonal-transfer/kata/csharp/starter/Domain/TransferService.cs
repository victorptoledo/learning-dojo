using Dojo.Adapters;
using Dojo.Legacy;

namespace Dojo.Domain;

/// <summary>
/// Moves money between accounts. The domain reaches straight into the global account dictionary,
/// the 2009 rate feed and the console, and it debits before it has checked everything: a
/// transfer to an unknown account, or between currencies without a rate, loses the money.
/// </summary>
public class TransferService
{
    public void Transfer(string fromId, string toId, long cents)
    {
        if (!InMemoryBank.Accounts.TryGetValue(fromId, out var from))
        {
            throw new ArgumentException($"unknown account: {fromId}");
        }
        if (from.BalanceCents < cents)
        {
            throw new InsufficientFundsException($"insufficient funds in {fromId}");
        }
        from.BalanceCents -= cents;

        if (!InMemoryBank.Accounts.TryGetValue(toId, out var to))
        {
            throw new ArgumentException($"unknown account: {toId}");
        }
        var credited = cents;
        if (from.Currency != to.Currency)
        {
            var answer = new LegacyFxFeed().Quote(from.Currency + to.Currency);
            if (answer == "N/A")
            {
                throw new RateUnavailableException($"{from.Currency} to {to.Currency}");
            }
            var rate = decimal.Parse(answer.Split('=')[1], System.Globalization.CultureInfo.InvariantCulture);
            credited = (long)Math.Round(rate * cents, MidpointRounding.ToEven);
        }
        to.BalanceCents += credited;
        Console.WriteLine($"transferred {cents} {from.Currency} from {fromId} to {toId}");
    }
}
