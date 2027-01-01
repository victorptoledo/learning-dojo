using Dojo.Library.Domain;

namespace Dojo.Library.Application;

/// <summary>The use case: a book comes back, maybe late.</summary>
public sealed class ReturnBook(ILoans loans, INotifier notifier, TimeProvider clock)
{
    public long GiveBack(string isbn)
    {
        var loan = loans.ByIsbn(isbn) ?? throw new ArgumentException($"not on loan: {isbn}");
        loans.Remove(isbn);
        var fee = loan.LateFeeCents(DateOnly.FromDateTime(clock.GetUtcNow().UtcDateTime));
        if (fee > 0)
        {
            notifier.Send(loan.MemberId, $"Late fee: {fee} cents");
        }

        return fee;
    }
}
