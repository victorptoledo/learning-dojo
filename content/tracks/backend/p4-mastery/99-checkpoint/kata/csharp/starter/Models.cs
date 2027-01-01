using System.Text.Json.Serialization;

namespace Dojo;

/// <summary>Written in upper case in JSON and in the database.</summary>
[JsonConverter(typeof(JsonStringEnumConverter<OrderStatus>))]
public enum OrderStatus
{
    [JsonStringEnumMemberName("PENDING")]
    Pending,
    [JsonStringEnumMemberName("CONFIRMED")]
    Confirmed,
    [JsonStringEnumMemberName("CANCELLED")]
    Cancelled,
}

/// <summary>The body of POST /checkout.</summary>
public sealed record CheckoutRequest(string CustomerName, string Sku, int Quantity, long TotalCents, string Address)
{
    /// <summary>The request itself, or an exception that becomes a 400.</summary>
    public CheckoutRequest Validated() =>
        string.IsNullOrWhiteSpace(CustomerName) || string.IsNullOrWhiteSpace(Sku) || string.IsNullOrWhiteSpace(Address)
            ? throw new BadHttpRequestException("customerName, sku and address must not be blank")
            : Quantity <= 0 || TotalCents <= 0
                ? throw new BadHttpRequestException("quantity and totalCents must be above 0")
                : this;
}

/// <summary>The path is "saga" or "legacy": which implementation served the checkout.</summary>
public sealed record CheckoutResult(long OrderId, OrderStatus Status, string? Reason, string Path);

public sealed record OrderView(long Id, string Customer, OrderStatus Status, string? Reason);
