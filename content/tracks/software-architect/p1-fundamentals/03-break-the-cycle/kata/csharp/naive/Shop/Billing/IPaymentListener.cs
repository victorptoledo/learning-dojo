namespace Dojo.Shop.Billing;

/// <summary>A port: billing announces a paid invoice without knowing who listens.</summary>
public interface IPaymentListener
{
    void InvoicePaid(string orderId);
}
