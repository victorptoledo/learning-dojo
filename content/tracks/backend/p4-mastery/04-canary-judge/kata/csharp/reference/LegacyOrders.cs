using System.Globalization;
using System.Text.RegularExpressions;

namespace Dojo;

/// <summary>The anti-corruption layer: the legacy codes, padding and number formats stop here.</summary>
public static partial class LegacyOrders
{
    /// <summary>The legacy record as an Order, or a LegacyDataException.</summary>
    public static Order Translate(IReadOnlyDictionary<string, string> record) =>
        new(Required(record, "ORD_ID"), Required(record, "CUST_NM"), Status(Required(record, "STAT_CD")), Cents(record));

    private static OrderStatus Status(string code) => code switch
    {
        "A" => OrderStatus.Open,
        "C" => OrderStatus.Closed,
        "X" => OrderStatus.Cancelled,
        _ => throw new LegacyDataException($"STAT_CD has an unknown code: {code}"),
    };

    private static long Cents(IReadOnlyDictionary<string, string> record)
    {
        var amount = Amount.Match(record.GetValueOrDefault("AMT", ""));
        if (!amount.Success)
        {
            throw new LegacyDataException("AMT is not nine digits of cents");
        }

        var cents = long.Parse(amount.Groups[1].Value, CultureInfo.InvariantCulture);
        return amount.Groups[2].Length > 0 ? -cents : cents;
    }

    private static string Required(IReadOnlyDictionary<string, string> record, string field)
    {
        var value = record.GetValueOrDefault(field, "").Trim();
        return value.Length > 0 ? value : throw new LegacyDataException($"{field} is missing or blank");
    }

    /// <summary>\z is the end of the text; $ would allow a line break after it.</summary>
    [GeneratedRegex(@"^([0-9]{9})(-?)\z")]
    private static partial Regex Amount { get; }
}
