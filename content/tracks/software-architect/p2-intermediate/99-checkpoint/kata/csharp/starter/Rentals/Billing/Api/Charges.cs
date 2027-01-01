namespace Dojo.Rentals.Billing.Api;

/// <summary>Do not change it.</summary>
public sealed record ChargeRequest(string CustomerId, string Reference, long AmountCents);

/// <summary>Do not change it.</summary>
public sealed record ChargeReceipt(string ChargeId, string CustomerId, string Reference, long AmountCents);
