namespace Dojo;

/// <summary>
/// An order and its life cycle: created, paid, shipped, delivered, or cancelled. The status is
/// a string, every method re-checks it, and the fields that only make sense in one status (the
/// tracking number, the refund) sit next to each other whether they apply or not.
/// </summary>
public class Order(string id, long totalCents)
{
    private string? trackingNumber;
    private string? cancelReason;
    private long refundedCents;

    public string Status { get; private set; } = "CREATED";

    public void Pay()
    {
        if (Status != "CREATED")
        {
            throw new InvalidOperationException($"cannot pay an order that is {Status.ToLowerInvariant()}");
        }
        Status = "PAID";
    }

    public void Ship(string? tracking)
    {
        if (Status != "PAID")
        {
            throw new InvalidOperationException($"cannot ship an order that is {Status.ToLowerInvariant()}");
        }
        if (string.IsNullOrWhiteSpace(tracking))
        {
            throw new ArgumentException("a shipment needs a tracking number");
        }
        trackingNumber = tracking;
        Status = "SHIPPED";
    }

    public void Deliver()
    {
        if (Status != "SHIPPED")
        {
            throw new InvalidOperationException($"cannot deliver an order that is {Status.ToLowerInvariant()}");
        }
        Status = "DELIVERED";
    }

    public void Cancel(string reason)
    {
        if (Status == "CREATED")
        {
            refundedCents = 0;
        }
        else if (Status == "PAID")
        {
            refundedCents = totalCents;
        }
        else
        {
            throw new InvalidOperationException($"cannot cancel an order that is {Status.ToLowerInvariant()}");
        }
        cancelReason = reason;
        Status = "CANCELLED";
    }

    public string Describe()
    {
        if (Status == "CREATED") return $"{id}: created";
        if (Status == "PAID") return $"{id}: paid {Money(totalCents)}";
        if (Status == "SHIPPED") return $"{id}: shipped with {trackingNumber}";
        if (Status == "DELIVERED") return $"{id}: delivered with {trackingNumber}";
        return $"{id}: cancelled ({cancelReason}), refunded {Money(refundedCents)}";
    }

    private static string Money(long cents) => $"{cents / 100}.{cents % 100:00}";
}
