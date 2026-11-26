namespace Dojo;

/// <summary>The built-in rules, each usable and testable on its own, and the factory that names them.</summary>
public static class ShippingRules
{
    public static long Standard(Parcel parcel)
    {
        var price = 499 + StartedKilos(parcel.Grams - 2000) * 150;
        if (Abroad(parcel)) price += 700;
        return price + FragileSurcharge(parcel);
    }

    public static long Express(Parcel parcel)
    {
        var price = 1299 + StartedKilos(parcel.Grams) * 250;
        if (Abroad(parcel)) price *= 2;
        return price + FragileSurcharge(parcel);
    }

    public static long Pickup(Parcel parcel)
    {
        if (parcel.Grams > 10_000) throw new ArgumentException("pickup points take parcels up to 10 kg");
        if (Abroad(parcel)) throw new ArgumentException("pickup points exist only in PT");
        return 199;
    }

    public static long Freight(Parcel parcel)
    {
        if (parcel.Grams < 30_000) throw new ArgumentException("freight starts at 30 kg");
        return 4500 + StartedKilos(parcel.Grams) * 80;
    }

    /// <summary>The rules the shop offers today, by method name.</summary>
    public static IReadOnlyDictionary<string, ShippingRule> BuiltIn() => new Dictionary<string, ShippingRule>
    {
        ["standard"] = Standard,
        ["express"] = Express,
        ["pickup"] = Pickup,
        ["freight"] = Freight,
    };

    private static long StartedKilos(int grams) => grams <= 0 ? 0 : (grams + 999) / 1000;

    private static bool Abroad(Parcel parcel) => parcel.Country != "PT";

    private static long FragileSurcharge(Parcel parcel) => parcel.Fragile ? 300 : 0;
}
