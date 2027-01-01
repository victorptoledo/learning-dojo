namespace Dojo;

/// <summary>What can go wrong with a payment, and the status of its answer.</summary>
public sealed class PaymentException : Exception
{
    private PaymentException(int status, string message)
        : base(message) => Status = status;

    public int Status { get; }

    public static PaymentException Declined(string message) => new(402, message);

    public static PaymentException InProgress() =>
        new(409, "a request with this Idempotency-Key is still in progress");

    public static PaymentException KeyReused() =>
        new(422, "this Idempotency-Key was used for a different request");
}
