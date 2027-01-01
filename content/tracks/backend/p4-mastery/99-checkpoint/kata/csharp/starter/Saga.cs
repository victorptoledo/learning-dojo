using System.Collections.Concurrent;

namespace Dojo;

/// <summary>
/// Reserving, Charging and Shipping mean "this step is next (or was running when the process died)".
/// Compensating means that a step failed and the earlier ones are being undone.
/// </summary>
public enum SagaStep
{
    Reserving,
    Charging,
    Shipping,
    Done,
    Compensating,
    Compensated,
}

/// <summary>The state of a saga. Its id is also the idempotency key for every remote service, and FailedAt
/// is the step that failed, once it is compensating.</summary>
public sealed record Saga(
    string Id, long OrderId, CheckoutRequest Request, SagaStep Step, SagaStep? FailedAt = null, string? Reason = null)
{
    public Saga(long orderId, CheckoutRequest request)
        : this(Guid.NewGuid().ToString(), orderId, request, SagaStep.Reserving)
    {
    }

    public bool IsFinished => Step is SagaStep.Done or SagaStep.Compensated;

    public Saga MoveTo(SagaStep step) => this with { Step = step };

    /// <summary>The current step failed for a business reason: undo the steps before it.</summary>
    public Saga Fail(string reason) =>
        this with { Step = SagaStep.Compensating, FailedAt = Step, Reason = reason };
}

/// <summary>Stands for the table of sagas: every method is one short transaction.</summary>
public sealed class SagaStore
{
    private readonly ConcurrentDictionary<string, Saga> sagas = new();

    /// <summary>Inserts the saga, or replaces the one with the same id.</summary>
    public void Save(Saga saga) => sagas[saga.Id] = saga;

    /// <summary>The saga, or a KeyNotFoundException.</summary>
    public Saga Get(string id) => sagas[id];

    public IReadOnlyList<Saga> All() => [.. sagas.Values];
}
