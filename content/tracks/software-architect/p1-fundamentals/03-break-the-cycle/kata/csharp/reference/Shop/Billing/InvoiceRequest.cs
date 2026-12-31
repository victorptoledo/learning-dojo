namespace Dojo.Shop.Billing;

/// <summary>What billing needs to write an invoice, in billing's own words.</summary>
public sealed record InvoiceRequest(string OrderId, string Customer, long NetCents);
