using System.Text.Json.Serialization;

namespace Dojo;

/// <summary>
/// The customer as the business models it now: split names, several emails (the first is the
/// primary one), a status that can also be Suspended, and a country (ISO 3166 alpha-2, or null when
/// unknown). The version goes up on every change.
/// </summary>
public sealed record Customer(
    long Id,
    string GivenName,
    string FamilyName,
    IReadOnlyList<string> Emails,
    string? PhoneNumber,
    CustomerStatus Status,
    string? Country,
    long Version);

/// <summary>
/// Suspended is new: clients of the first API version only know ACTIVE and INACTIVE. In JSON the
/// names are in capitals.
/// </summary>
[JsonConverter(typeof(JsonStringEnumConverter<CustomerStatus>))]
public enum CustomerStatus
{
    [JsonStringEnumMemberName("ACTIVE")]
    Active,

    [JsonStringEnumMemberName("INACTIVE")]
    Inactive,

    [JsonStringEnumMemberName("SUSPENDED")]
    Suspended,
}
