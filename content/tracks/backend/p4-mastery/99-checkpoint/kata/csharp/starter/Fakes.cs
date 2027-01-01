namespace Dojo;

/// <summary>The fakes live outside the process: a crash does not reset them. Written for you.</summary>
public sealed class FakeInventory : IInventory
{
    public Dictionary<string, int> Stock { get; } = new() { ["BOOK"] = 100, ["LAMP"] = 2 };

    public Dictionary<string, (string Sku, int Quantity)> Reservations { get; } = [];

    public bool CrashOnNextRelease { get; set; }

    public async Task ReserveAsync(string sagaId, string sku, int quantity)
    {
        await Task.Yield();
        if (Reservations.ContainsKey(sagaId))
        {
            return;
        }

        var available = Stock.GetValueOrDefault(sku);
        if (available < quantity)
        {
            throw new StepFailedException("out of stock");
        }

        Stock[sku] = available - quantity;
        Reservations[sagaId] = (sku, quantity);
    }

    public async Task ReleaseAsync(string sagaId)
    {
        await Task.Yield();
        if (CrashOnNextRelease)
        {
            CrashOnNextRelease = false;
            throw new CrashException("the process died while it released the stock");
        }

        if (Reservations.Remove(sagaId, out var reservation))
        {
            Stock[reservation.Sku] += reservation.Quantity;
        }
    }
}

public sealed class FakePayments : IPayments
{
    public Dictionary<string, long> Charges { get; } = [];

    public HashSet<string> Refunded { get; } = [];

    /// <summary>How many times ChargeAsync was called.</summary>
    public int Calls { get; private set; }

    public bool DeclineNext { get; set; }

    public bool CrashAfterNextCharge { get; set; }

    /// <summary>The money kept: every charge that was not refunded.</summary>
    public long CapturedCents => Charges.Where(charge => !Refunded.Contains(charge.Key)).Sum(charge => charge.Value);

    public async Task ChargeAsync(string sagaId, long cents)
    {
        await Task.Yield();
        Calls++;
        if (!Charges.ContainsKey(sagaId))
        {
            if (DeclineNext)
            {
                DeclineNext = false;
                throw new StepFailedException("card declined");
            }

            Charges[sagaId] = cents;
        }

        if (CrashAfterNextCharge)
        {
            CrashAfterNextCharge = false;
            throw new CrashException("the process died after the card was charged");
        }
    }

    public async Task RefundAsync(string sagaId)
    {
        await Task.Yield();
        if (Charges.ContainsKey(sagaId))
        {
            Refunded.Add(sagaId);
        }
    }
}

/// <summary>Nobody can deliver to Atlantis.</summary>
public sealed class FakeShipping : IShipping
{
    public Dictionary<string, string> Scheduled { get; } = [];

    public async Task ScheduleAsync(string sagaId, string address)
    {
        await Task.Yield();
        if (address.Contains("Atlantis"))
        {
            throw new StepFailedException("undeliverable");
        }

        Scheduled.TryAdd(sagaId, address);
    }
}
