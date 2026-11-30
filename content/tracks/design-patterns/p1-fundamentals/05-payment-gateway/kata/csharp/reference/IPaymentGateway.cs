namespace Dojo;

/// <summary>
/// What checkout needs from a payment provider, in our own terms. Throws
/// <see cref="PaymentDeclinedException"/> or <see cref="GatewayUnavailableException"/>.
/// </summary>
public interface IPaymentGateway
{
    Receipt Charge(Payment payment);
}
