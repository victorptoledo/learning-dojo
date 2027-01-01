namespace Dojo.Legacy;

/// <summary>
/// The pricing engine from 2009. A library: do not change it. Every rounding step is integer
/// division, and the shop's invoices depend on it.
/// </summary>
public sealed class PriceEngine
{
    /// <param name="cat">"BK" books, "EL" electronics, "GR" grocery</param>
    /// <param name="unit">unit price in cents</param>
    /// <param name="qty">quantity</param>
    /// <param name="custType">"M" member, "G" guest</param>
    public long Calc(string cat, long unit, int qty, string custType)
    {
        if (qty < 1 || unit < 0)
        {
            throw new ArgumentException("bad line");
        }

        if (custType != "M" && custType != "G")
        {
            throw new ArgumentException("bad customer type " + custType);
        }

        var t = unit * qty;
        switch (cat)
        {
            case "BK":
                if (custType == "M")
                {
                    t = t * 95 / 100;
                }

                if (qty >= 10)
                {
                    t = t * 90 / 100;
                }

                return t;
            case "EL":
                if (qty >= 3)
                {
                    t = t * 97 / 100;
                }

                return t + 150L * qty;
            case "GR":
                if (t < 1000)
                {
                    t = t + 300;
                }

                if (custType == "M")
                {
                    t = t * 90 / 100;
                }

                return t;
            default:
                throw new ArgumentException("unknown category " + cat);
        }
    }
}
