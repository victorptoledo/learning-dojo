namespace Dojo;

/// <summary>
/// An invoice, as the domain keeps it: money in minor units (cents) with its currency, a due date
/// (a calendar day, no time) and the instant it was issued. Written for you.
/// </summary>
public sealed record Invoice(
    long Id, string Tenant, string Customer, long AmountCents, string Currency, DateOnly DueDate,
    DateTimeOffset IssuedAt, string Status)
{
    public const string Open = "OPEN";
    public const string Paid = "PAID";
}
