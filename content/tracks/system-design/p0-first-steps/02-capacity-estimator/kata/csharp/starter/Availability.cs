namespace Dojo;

/// <summary>Availability of compositions. Availabilities are fractions: 0.999 means 99.9 %.</summary>
public static class Availability
{
    /// <summary>All parts are needed: the availabilities multiply.</summary>
    public static double Serial(params double[] parts)
    {
        throw new NotImplementedException("todo serial");
    }

    /// <summary>Any one of the independent copies is enough.</summary>
    public static double Parallel(double each, int copies)
    {
        throw new NotImplementedException("todo parallel");
    }

    /// <summary>Downtime in a 365-day year, rounded to whole seconds.</summary>
    public static TimeSpan DowntimePerYear(double availability)
    {
        throw new NotImplementedException("todo downtime");
    }
}
