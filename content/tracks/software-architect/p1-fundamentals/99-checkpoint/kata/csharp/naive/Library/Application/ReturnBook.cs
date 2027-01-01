using Dojo.Library.Domain;

namespace Dojo.Library.Application;

/// <summary>The use case: a book comes back, maybe late.</summary>
public sealed class ReturnBook(ILoans loans, INotifier notifier, TimeProvider? clock = null)
{
    private readonly TimeProvider clock = clock ?? TimeProvider.System;

    public long GiveBack(string isbn)
    {
        var loan = loans.ByIsbn(isbn) ?? throw new ArgumentException($"not on loan: {isbn}");
        loans.Remove(isbn);
        var fee = loan.LateFeeCents(DateOnly.FromDateTime(this.clock.GetUtcNow().UtcDateTime));
        if (fee > 0)
        {
            notifier.Send(loan.MemberId, $"Late fee: {fee} cents");
        }

        return fee;
    }
}
