using System.Globalization;

namespace Dojo;

/// <summary>Given: how a value is written in a report. Whole numbers have no decimals.</summary>
public static class Numbers
{
    public static string Format(double value) =>
        value == Math.Round(value) && Math.Abs(value) < 1e15
            ? ((long)value).ToString(CultureInfo.InvariantCulture)
            : value.ToString("R", CultureInfo.InvariantCulture);
}
