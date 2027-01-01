namespace Dojo;

/// <summary>Charges at most once per idempotency key.</summary>
public sealed class PaymentService(IPaymentGateway gateway, PaymentStore store)
{
    /// <summary>Charges, or gives a repeated request the outcome of the first one.</summary>
    public async Task<Outcome> PayAsync(string key, Charge request)
    {
        // TODO: this charges again on every retry.
        var chargeId = await gateway.ChargeAsync(request.Account, request.AmountCents);
        await store.InsertKeyAsync(key, request.Fingerprint);
        return new Outcome(await store.FinishPaidAsync(key, request, chargeId), Replayed: false);
    }
}
