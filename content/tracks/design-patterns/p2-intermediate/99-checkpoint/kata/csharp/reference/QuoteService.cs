namespace Dojo;

/// <summary>The old API, kept for its callers: builds a request and wires the audit log and the sales mail as listeners.</summary>
public class QuoteService
{
    private readonly QuoteEngine engine = new(PricingSteps.Standard());

    public QuoteService(AuditLog audit, SalesTeamMail mail)
    {
        engine.Subscribe((request, quote) => audit.Record($"{request.Customer} {request.Product} x{request.Quantity} = {quote.Cents}"));
        engine.Subscribe((request, quote) =>
        {
            if (quote.Cents > 100_000)
            {
                mail.Send($"Big quote for {request.Customer}: {quote.Cents}");
            }
        });
    }

    public Quote Quote(string customer, string product, int quantity, long unitCents, bool vip, string? coupon, bool express) =>
        engine.Quote(QuoteRequest.NewBuilder()
            .Customer(customer).Product(product).Quantity(quantity).UnitCents(unitCents)
            .Vip(vip).Coupon(coupon).Express(express)
            .Build());
}
