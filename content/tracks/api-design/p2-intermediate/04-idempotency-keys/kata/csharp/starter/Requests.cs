namespace Dojo;

/// <summary>The body of POST /payments. Records compare by value.</summary>
public sealed record PaymentRequest(string Account, long AmountCents);

/// <summary>The body of POST /refunds.</summary>
public sealed record RefundRequest(string PaymentId, long AmountCents);

public sealed record Payment(string Id, string Account, long AmountCents, string ChargeId);

public sealed record Refund(string Id, string PaymentId, long AmountCents);
