using Dojo.Library.Adapters;

namespace Dojo.Library.Application;

/// <summary>The use case: a book comes back, maybe late.</summary>
public sealed class ReturnBook
{
    public long GiveBack(string isbn)
    {
        var loan = InMemoryLoans.Instance.ByIsbn(isbn) ?? throw new ArgumentException($"not on loan: {isbn}");
        InMemoryLoans.Instance.Remove(isbn);
        var fee = loan.LateFeeCents(DateOnly.FromDateTime(DateTime.Now));
        if (fee > 0)
        {
            ConsoleNotifier.Send(loan.MemberId, $"Late fee: {fee} cents");
        }

        return fee;
    }
}
