namespace Dojo;

public sealed record Order(long Id, string Customer, long TotalCents);

/// <summary>The body of POST /orders. A field that is not in the JSON is null.</summary>
public sealed record NewOrder(string? Customer, long? TotalCents)
{
    /// <summary>The values, or a BadHttpRequestException (400).</summary>
    public (string Customer, long TotalCents) Validated() =>
        string.IsNullOrWhiteSpace(Customer) || TotalCents is not > 0
            ? throw new BadHttpRequestException("send a customer that is not blank, and a totalCents above 0")
            : (Customer.Trim(), TotalCents.Value);
}

/// <summary>422.</summary>
public sealed class OrderRefusedException(string customer) : Exception($"orders from {customer} are refused");
