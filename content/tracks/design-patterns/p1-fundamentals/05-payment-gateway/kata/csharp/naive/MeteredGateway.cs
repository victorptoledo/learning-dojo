namespace Dojo;

/// <summary>Decorator: counts the calls that succeed and the calls that fail, and changes nothing else.</summary>
public sealed class MeteredGateway(IPaymentGateway inner) : IPaymentGateway
{
    public int Successes { get; private set; }

    public int Failures { get; private set; }

    public Receipt Charge(Payment payment)
    {
        try
        {
            var receipt = inner.Charge(payment);
            Successes++;
            return receipt;
        }
        catch (Exception)
        {
            Failures++;
            throw;
        }
    }
}
