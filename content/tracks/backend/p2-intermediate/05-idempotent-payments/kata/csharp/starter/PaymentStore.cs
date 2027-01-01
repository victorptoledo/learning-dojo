namespace Dojo;

/// <summary>
/// What happened to one key. Neither paid nor declined: the first request is still running.
/// </summary>
public sealed record KeyRecord(string Fingerprint, Payment? Payment = null, string? Declined = null);

/// <summary>The key is already there, as with a primary key.</summary>
public sealed class DuplicateKeyException(string key) : Exception($"the key {key} is already there");

/// <summary>Stands for the database: every method is one short transaction. Written for you.</summary>
public sealed class PaymentStore
{
    private readonly Lock gate = new();
    private readonly Dictionary<string, KeyRecord> keys = [];
    private long nextId = 1;

    /// <summary>Inserts a key that is still running, or throws DuplicateKeyException.</summary>
    public async Task InsertKeyAsync(string key, string fingerprint)
    {
        await Task.Yield();
        lock (gate)
        {
            if (!keys.TryAdd(key, new KeyRecord(fingerprint)))
            {
                throw new DuplicateKeyException(key);
            }
        }
    }

    public async Task<KeyRecord?> FindKeyAsync(string key)
    {
        await Task.Yield();
        lock (gate)
        {
            return keys.GetValueOrDefault(key);
        }
    }

    /// <summary>Saves the payment and finishes the key, in one transaction.</summary>
    public async Task<Payment> FinishPaidAsync(string key, Charge charge, string chargeId)
    {
        await Task.Yield();
        lock (gate)
        {
            var payment = new Payment(nextId++, charge.Account, charge.AmountCents, chargeId);
            keys[key] = keys[key] with { Payment = payment };
            return payment;
        }
    }

    public async Task FinishDeclinedAsync(string key, string message)
    {
        await Task.Yield();
        lock (gate)
        {
            keys[key] = keys[key] with { Declined = message };
        }
    }
}
