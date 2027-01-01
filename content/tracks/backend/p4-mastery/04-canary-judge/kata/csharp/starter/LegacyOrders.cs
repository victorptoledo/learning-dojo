namespace Dojo;

/// <summary>The anti-corruption layer: the legacy codes, padding and number formats stop here.</summary>
public static class LegacyOrders
{
    /// <summary>The legacy record as an Order, or a LegacyDataException.</summary>
    public static Order Translate(IReadOnlyDictionary<string, string> record) =>
        throw new NotImplementedException("todo translate each field, and name the one that is wrong");
}
