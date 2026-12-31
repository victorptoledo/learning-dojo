using Dojo.Legacy.Crm;
using Dojo.Rentals.Booking.Domain;
using System.Globalization;

namespace Dojo.Rentals.Booking.Acl;

/// <summary>The anti-corruption layer: the only class that speaks the CRM's language.</summary>
public sealed class CrmCustomerDirectory(CrmClient crm) : ICustomerDirectory
{
    public Customer? Find(string customerId)
    {
        if (crm.FetchCustomer(customerId) is not { } record)
        {
            return null;
        }

        return new Customer(
            customerId,
            DisplayName(record["CUST_NM"]),
            StandingOf(record["STAT_CD"]),
            long.Parse(record["CRDT_LMT"], CultureInfo.InvariantCulture),
            Business: record.GetValueOrDefault("SEG") == "02");
    }

    private static Standing StandingOf(string code) => code switch
    {
        "A" => Standing.Good,
        "S" => Standing.Suspended,
        "X" => Standing.Closed,
        _ => throw new InvalidOperationException($"unknown CRM status {code}"),
    };

    /// <summary>"HOPPER, GRACE BREWSTER" becomes "Grace Brewster Hopper".</summary>
    private static string DisplayName(string crmName)
    {
        var (family, given) = crmName.Split(',', 2) is [var before, var after] ? (before, after) : (crmName, "");
        var words = $"{given} {family}".Split(' ', StringSplitOptions.RemoveEmptyEntries);
        return string.Join(' ', words.Select(word => char.ToUpperInvariant(word[0]) + word[1..].ToLowerInvariant()));
    }
}
