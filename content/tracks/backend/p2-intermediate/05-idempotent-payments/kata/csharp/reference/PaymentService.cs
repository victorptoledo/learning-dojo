namespace Dojo;

/// <summary>Charges at most once per idempotency key.</summary>
public sealed class PaymentService(IPaymentGateway gateway, PaymentStore store)
{
    /// <summary>Charges, or gives a repeated request the outcome of the first one.</summary>
    public async Task<Outcome> PayAsync(string key, Charge request)
    {
        try
        {
            await store.InsertKeyAsync(key, request.Fingerprint);
        }
        catch (DuplicateKeyException)
        {
            return await ReplayAsync(key, request.Fingerprint);
        }

        try
        {
            var chargeId = await gateway.ChargeAsync(request.Account, request.AmountCents);
            return new Outcome(await store.FinishPaidAsync(key, request, chargeId), Replayed: false);
        }
        catch (CardDeclinedException declined)
        {
            await store.FinishDeclinedAsync(key, declined.Message);
            throw PaymentException.Declined(declined.Message);
        }
    }

    private async Task<Outcome> ReplayAsync(string key, string fingerprint) =>
        await store.FindKeyAsync(key) switch
        {
            { } record when record.Fingerprint != fingerprint => throw PaymentException.KeyReused(),
            { Payment: { } payment } => new Outcome(payment, Replayed: true),
            { Declined: { } message } => throw PaymentException.Declined(message),
            _ => throw PaymentException.InProgress(),
        };
}
