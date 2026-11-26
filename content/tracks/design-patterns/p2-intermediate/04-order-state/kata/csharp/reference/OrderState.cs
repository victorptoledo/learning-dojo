namespace Dojo;

/// <summary>
/// The state of an order. Each state is a record that carries only the data that exists in
/// that state and overrides only the transitions it allows; the base refuses the rest. The
/// constructor is private, so the five nested records are the whole family.
/// </summary>
public abstract record OrderState
{
    private OrderState()
    {
    }

    /// <summary>The state's name in lower case: "created", "paid" ...</summary>
    public abstract string Name { get; }

    public virtual OrderState Pay() => throw Refused("pay");

    public virtual OrderState Ship(string? tracking) => throw Refused("ship");

    public virtual OrderState Deliver() => throw Refused("deliver");

    public virtual OrderState Cancel(string reason) => throw Refused("cancel");

    private InvalidOperationException Refused(string action) => new($"cannot {action} an order that is {Name}");

    public sealed record Created(long TotalCents) : OrderState
    {
        public override string Name => "created";

        public override OrderState Pay() => new Paid(TotalCents);

        public override OrderState Cancel(string reason) => new Cancelled(reason, 0);
    }

    public sealed record Paid(long TotalCents) : OrderState
    {
        public override string Name => "paid";

        public override OrderState Ship(string? tracking) =>
            string.IsNullOrWhiteSpace(tracking)
                ? throw new ArgumentException("a shipment needs a tracking number")
                : new Shipped(tracking);

        public override OrderState Cancel(string reason) => new Cancelled(reason, TotalCents);
    }

    public sealed record Shipped(string Tracking) : OrderState
    {
        public override string Name => "shipped";

        public override OrderState Deliver() => new Delivered(Tracking);
    }

    public sealed record Delivered(string Tracking) : OrderState
    {
        public override string Name => "delivered";
    }

    public sealed record Cancelled(string Reason, long RefundedCents) : OrderState
    {
        public override string Name => "cancelled";
    }
}
