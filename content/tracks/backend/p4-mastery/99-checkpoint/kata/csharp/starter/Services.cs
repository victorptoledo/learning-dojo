namespace Dojo;

/// <summary>A service refused the step for a business reason (out of stock, card declined).</summary>
public sealed class StepFailedException(string reason) : Exception(reason);

/// <summary>
/// Stands for the process dying in the middle of a saga (a deploy, an out-of-memory kill). It is not a
/// business failure: nothing should catch it. What was saved before it is all that a later run has.
/// </summary>
public sealed class CrashException(string message) : Exception(message);

/// <summary>Every call to a service is idempotent by sagaId.</summary>
public interface IInventory
{
    /// <summary>Throws StepFailedException when it is out of stock.</summary>
    Task ReserveAsync(string sagaId, string sku, int quantity);

    /// <summary>Gives back what this saga reserved; nothing if it reserved nothing.</summary>
    Task ReleaseAsync(string sagaId);
}

public interface IPayments
{
    /// <summary>Throws StepFailedException when the card is declined.</summary>
    Task ChargeAsync(string sagaId, long cents);

    /// <summary>Gives back what this saga charged; nothing if it charged nothing.</summary>
    Task RefundAsync(string sagaId);
}

public interface IShipping
{
    /// <summary>Throws StepFailedException when nobody can deliver there.</summary>
    Task ScheduleAsync(string sagaId, string address);
}
