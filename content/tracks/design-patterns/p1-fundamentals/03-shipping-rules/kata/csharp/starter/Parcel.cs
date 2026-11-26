namespace Dojo;

/// <summary>A parcel to ship: its weight in grams, the destination country code and whether it is fragile.</summary>
public sealed record Parcel
{
    public Parcel(int grams, string country, bool fragile = false)
    {
        if (grams <= 0)
        {
            throw new ArgumentException("a parcel weighs something");
        }
        (Grams, Country, Fragile) = (grams, country, fragile);
    }

    public int Grams { get; }

    public string Country { get; }

    public bool Fragile { get; }
}
