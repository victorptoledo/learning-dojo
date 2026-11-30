namespace Dojo;

/// <summary>A payment to take: the customer's account, the amount in cents and the ISO currency.</summary>
public sealed record Payment(string Account, long Cents, string Currency);

/// <summary>Proof of an accepted payment: the provider's reference and the amount in cents.</summary>
public sealed record Receipt(string Reference, long Cents);

/// <summary>The provider refused the payment. Trying again will not help.</summary>
public class PaymentDeclinedException(string message) : Exception(message);

/// <summary>The provider could not take the payment right now. Trying again may work.</summary>
public class GatewayUnavailableException(string message) : Exception(message);
