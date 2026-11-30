namespace Dojo;

/// <summary>One link of the pricing pipeline: returns the quote unchanged or adjusted.</summary>
public delegate Quote PricingStep(QuoteRequest request, Quote quote);

/// <summary>The built-in pricing rules.</summary>
public static class PricingSteps
{
    public static Quote BulkDiscount(QuoteRequest request, Quote quote) =>
        request.Quantity >= 10 ? quote.Adjusted(quote.Cents - quote.Cents * 5 / 100, "bulk -5%") : quote;

    public static Quote VipDiscount(QuoteRequest request, Quote quote) =>
        request.Vip ? quote.Adjusted(quote.Cents - quote.Cents * 10 / 100, "vip -10%") : quote;

    public static Quote Coupon(QuoteRequest request, Quote quote) =>
        request.Coupon == "SAVE5" ? quote.Adjusted(Math.Max(0, quote.Cents - 500), "coupon SAVE5") : quote;

    public static Quote ExpressShipping(QuoteRequest request, Quote quote) =>
        request.Express ? quote.Adjusted(quote.Cents + 1500, "express +15.00") : quote;

    public static Quote Tax(QuoteRequest request, Quote quote) =>
        quote.Adjusted(quote.Cents + (quote.Cents * 23 + 50) / 100, "tax 23%");

    /// <summary>Today's rules, in today's order.</summary>
    public static IReadOnlyList<PricingStep> Standard() => [BulkDiscount, VipDiscount, Coupon, ExpressShipping, Tax];
}
