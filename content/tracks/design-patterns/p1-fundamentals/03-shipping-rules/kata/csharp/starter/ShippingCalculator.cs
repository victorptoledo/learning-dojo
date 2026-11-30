namespace Dojo;

/// <summary>
/// Prices a parcel for a shipping method. Every new carrier means another branch here, and the
/// rules of one method cannot be used or tested on their own.
/// </summary>
public class ShippingCalculator
{
    public long QuoteCents(string? method, Parcel parcel)
    {
        if (method is null)
        {
            throw new ArgumentException("unknown shipping method: null");
        }
        if (method == "standard")
        {
            long price = 499;
            if (parcel.Grams > 2000)
            {
                long extraKilos = (parcel.Grams - 2000 + 999) / 1000;
                price += extraKilos * 150;
            }
            if (parcel.Country != "PT")
            {
                price += 700;
            }
            if (parcel.Fragile)
            {
                price += 300;
            }
            return price;
        }
        else if (method == "express")
        {
            long kilos = (parcel.Grams + 999) / 1000;
            long price = 1299 + kilos * 250;
            if (parcel.Country != "PT")
            {
                price = price * 2;
            }
            if (parcel.Fragile)
            {
                price += 300;
            }
            return price;
        }
        else if (method == "pickup")
        {
            if (parcel.Grams > 10_000)
            {
                throw new ArgumentException("pickup points take parcels up to 10 kg");
            }
            if (parcel.Country != "PT")
            {
                throw new ArgumentException("pickup points exist only in PT");
            }
            return 199;
        }
        else if (method == "freight")
        {
            if (parcel.Grams < 30_000)
            {
                throw new ArgumentException("freight starts at 30 kg");
            }
            long kilos = (parcel.Grams + 999) / 1000;
            return 4500 + kilos * 80;
        }
        throw new ArgumentException($"unknown shipping method: {method}");
    }
}
