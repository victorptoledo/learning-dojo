namespace Dojo.Rentals.Billing.Api;

/// <summary>What billing publishes for other contexts.</summary>
public interface IBilling
{
    ChargeReceipt Charge(ChargeRequest request);

    IReadOnlyList<ChargeReceipt> Charges();
}
