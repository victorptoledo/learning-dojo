using Dojo.Rentals.Billing.Api;

namespace Dojo.Rentals.Billing.Internal;

/// <summary>Billing's implementation of its api, over its own ledger.</summary>
public sealed class BillingService : IBilling
{
    private readonly Ledger ledger = new();

    public ChargeReceipt Charge(ChargeRequest request)
    {
        var id = ledger.Post(request.CustomerId, request.Reference, request.AmountCents);
        return new ChargeReceipt(id, request.CustomerId, request.Reference, request.AmountCents);
    }

    public IReadOnlyList<ChargeReceipt> Charges() =>
        [.. ledger.Entries.Select(entry => new ChargeReceipt(entry.Id, entry.CustomerId, entry.Reference, entry.AmountCents))];
}
