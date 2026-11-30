namespace Dojo;

/// <summary>Decorator: tries again when the provider is unavailable, never when it declines.</summary>
public sealed class RetryingGateway : IPaymentGateway
{
    private readonly IPaymentGateway inner;
    private readonly int maxAttempts;

    public RetryingGateway(IPaymentGateway inner, int maxAttempts)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(maxAttempts, 1);
        this.inner = inner;
        this.maxAttempts = maxAttempts;
    }

    public Receipt Charge(Payment payment)
    {
        for (var attempt = 1; ; attempt++)
        {
            try
            {
                return inner.Charge(payment);
            }
            catch (GatewayUnavailableException) when (attempt < maxAttempts)
            {
                // the provider is busy: try again
            }
        }
    }
}
