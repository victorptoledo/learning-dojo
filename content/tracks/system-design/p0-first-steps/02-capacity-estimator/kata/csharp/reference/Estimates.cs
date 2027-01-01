namespace Dojo;

/// <summary>Back-of-the-envelope capacity arithmetic. Every count is rounded up.</summary>
public static class Estimates
{
    private const long SecondsPerDay = 86_400;

    /// <summary>Average requests per second over a 86,400-second day.</summary>
    public static long RequestsPerSecond(long dailyUsers, long requestsPerUserPerDay)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(dailyUsers);
        ArgumentOutOfRangeException.ThrowIfNegative(requestsPerUserPerDay);
        return CeilDiv(checked(dailyUsers * requestsPerUserPerDay), SecondsPerDay);
    }

    /// <summary>The peak load: average × factor (factor at least 1).</summary>
    public static long Peak(long average, double factor)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(average);
        if (!(factor >= 1))
        {
            throw new ArgumentException("the peak factor must be at least 1", nameof(factor));
        }
        return (long)Math.Ceiling(average * factor);
    }

    /// <summary>Total bytes stored over the days, every replica counted.</summary>
    public static long StorageBytes(long itemsPerDay, long bytesPerItem, int days, int replicas)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(itemsPerDay);
        ArgumentOutOfRangeException.ThrowIfNegative(bytesPerItem);
        ArgumentOutOfRangeException.ThrowIfNegative(days);
        ArgumentOutOfRangeException.ThrowIfNegative(replicas);
        return checked(itemsPerDay * bytesPerItem * days * replicas);
    }

    /// <summary>Servers so that none runs above the utilization at peak, plus one spare.</summary>
    public static long ServersNeeded(long peakRps, long rpsPerServer, int maxUtilizationPercent)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(peakRps);
        ArgumentOutOfRangeException.ThrowIfLessThan(rpsPerServer, 1);
        ArgumentOutOfRangeException.ThrowIfLessThan(maxUtilizationPercent, 1);
        ArgumentOutOfRangeException.ThrowIfGreaterThan(maxUtilizationPercent, 100);
        return CeilDiv(checked(peakRps * 100), checked(rpsPerServer * maxUtilizationPercent)) + 1;
    }

    /// <summary>Little's law: requests in flight = throughput × latency.</summary>
    public static long InFlight(long rps, TimeSpan latency)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(rps);
        ArgumentOutOfRangeException.ThrowIfLessThan(latency, TimeSpan.Zero);
        return CeilDiv(checked(rps * latency.Ticks), TimeSpan.TicksPerSecond);
    }

    private static long CeilDiv(long a, long b) => (a / b) + (a % b == 0 ? 0 : 1);
}
