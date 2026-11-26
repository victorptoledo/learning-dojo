namespace Dojo;

/// <summary>
/// The payment provider's SDK, version 2 from 2011. You cannot change it: it is a library.
/// Amounts are strings with two decimals ("12.50"), currencies are ISO codes, and the result
/// of a payment is a status code. After an accepted payment, <see cref="LastReference"/> gives
/// the provider's reference.
/// </summary>
public class LegacyPayClient
{
    public const int Ok = 0;
    public const int Declined = 1;
    public const int Busy = 2;

    private int counter;

    public string LastReference { get; private set; } = "";

    public virtual int Submit(string account, string amount, string currencyCode)
    {
        counter++;
        LastReference = $"LP-{counter}";
        return Ok;
    }
}
