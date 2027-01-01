using System.Text.Json.Serialization;

namespace Dojo;

/// <summary>An order. Totals are in cents.</summary>
public sealed record Order(long Id, string Customer, OrderStatus Status, long TotalCents, DateTimeOffset CreatedAt);

/// <summary>In JSON, and in the API's parameters, the names are in capitals: PENDING, PAID...</summary>
[JsonConverter(typeof(JsonStringEnumConverter<OrderStatus>))]
public enum OrderStatus
{
    [JsonStringEnumMemberName("PENDING")]
    Pending,

    [JsonStringEnumMemberName("PAID")]
    Paid,

    [JsonStringEnumMemberName("SHIPPED")]
    Shipped,

    [JsonStringEnumMemberName("CANCELLED")]
    Cancelled,
}
