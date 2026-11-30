namespace Dojo;

/// <summary>
/// Prices quotes. Seven positional parameters (two of them booleans that are easy to swap), the
/// pricing rules in one method in a fixed order, and the audit log and the sales mail called
/// directly at the end: a new rule or a new party interested in quotes means editing this class.
/// </summary>
public class QuoteService(AuditLog audit, SalesTeamMail mail)
{
    public Quote Quote(string customer, string product, int quantity, long unitCents, bool vip, string? coupon, bool express)
    {
        if (string.IsNullOrWhiteSpace(customer)) throw new ArgumentException("customer is required");
        if (string.IsNullOrWhiteSpace(product)) throw new ArgumentException("product is required");
        if (quantity < 1) throw new ArgumentException("quantity must be at least 1");
        if (unitCents < 0) throw new ArgumentException("unit price cannot be negative");

        var cents = quantity * unitCents;
        var adjustments = new List<string>();
        if (quantity >= 10)
        {
            cents -= cents * 5 / 100;
            adjustments.Add("bulk -5%");
        }
        if (vip)
        {
            cents -= cents * 10 / 100;
            adjustments.Add("vip -10%");
        }
        if (coupon == "SAVE5")
        {
            cents = Math.Max(0, cents - 500);
            adjustments.Add("coupon SAVE5");
        }
        if (express)
        {
            cents += 1500;
            adjustments.Add("express +15.00");
        }
        cents += (cents * 23 + 50) / 100;
        adjustments.Add("tax 23%");

        var quote = new Quote(customer, cents, adjustments);
        audit.Record($"{customer} {product} x{quantity} = {cents}");
        if (cents > 100_000)
        {
            mail.Send($"Big quote for {customer}: {cents}");
        }
        return quote;
    }
}
