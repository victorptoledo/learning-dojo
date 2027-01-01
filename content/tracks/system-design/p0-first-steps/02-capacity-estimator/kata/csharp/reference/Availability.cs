namespace Dojo;

/// <summary>Availability of compositions. Availabilities are fractions: 0.999 means 99.9 %.</summary>
public static class Availability
{
    private const long SecondsPerYear = 365L * 86_400;

    /// <summary>All parts are needed: the availabilities multiply.</summary>
    public static double Serial(params double[] parts)
    {
        if (parts.Length == 0)
        {
            throw new ArgumentException("at least one part is needed", nameof(parts));
        }
        return parts.Aggregate(1.0, (result, part) => result * Fraction(part));
    }

    /// <summary>Any one of the independent copies is enough.</summary>
    public static double Parallel(double each, int copies)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(copies, 1);
        return 1 - Math.Pow(1 - Fraction(each), copies);
    }

    /// <summary>Downtime in a 365-day year, rounded to whole seconds.</summary>
    public static TimeSpan DowntimePerYear(double availability)
    {
        return TimeSpan.FromSeconds(Math.Round((1 - Fraction(availability)) * SecondsPerYear));
    }

    private static double Fraction(double value) =>
        value is >= 0 and <= 1
            ? value
            : throw new ArgumentException($"an availability is a fraction between 0 and 1: {value}");
}
