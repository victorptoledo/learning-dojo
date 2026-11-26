namespace Dojo;

/// <summary>The observer: told about every quote the engine produces.</summary>
public delegate void QuoteListener(QuoteRequest request, Quote quote);

/// <summary>Runs the pricing steps in order and tells the listeners. Knows no rule and no listener by name.</summary>
public sealed class QuoteEngine(IEnumerable<PricingStep> steps)
{
    private readonly PricingStep[] steps = [.. steps];
    private readonly List<QuoteListener> listeners = [];

    /// <summary>How many listener calls threw. A failing listener never breaks a quote or the others.</summary>
    public int FailedNotifications { get; private set; }

    public Quote Quote(QuoteRequest request)
    {
        var quote = steps.Aggregate(
            new Quote(request.Customer, request.Quantity * request.UnitCents, []),
            (current, step) => step(request, current));
        foreach (var listener in listeners.ToArray())
        {
            try
            {
                listener(request, quote);
            }
            catch (Exception)
            {
                FailedNotifications++;
            }
        }
        return quote;
    }

    /// <summary>Disposing the subscription stops the notifications.</summary>
    public IDisposable Subscribe(QuoteListener listener)
    {
        listeners.Add(listener);
        return new Subscription(() => listeners.Remove(listener));
    }

    private sealed class Subscription(Action close) : IDisposable
    {
        public void Dispose() => close();
    }
}
