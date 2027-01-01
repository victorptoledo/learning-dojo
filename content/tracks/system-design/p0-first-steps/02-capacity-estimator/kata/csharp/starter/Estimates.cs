namespace Dojo;

/// <summary>Back-of-the-envelope capacity arithmetic. Every count is rounded up.</summary>
public static class Estimates
{
    /// <summary>Average requests per second over a 86,400-second day.</summary>
    public static long RequestsPerSecond(long dailyUsers, long requestsPerUserPerDay)
    {
        throw new NotImplementedException("todo requests per second");
    }

    /// <summary>The peak load: average × factor (factor at least 1).</summary>
    public static long Peak(long average, double factor)
    {
        throw new NotImplementedException("todo peak");
    }

    /// <summary>Total bytes stored over the days, every replica counted.</summary>
    public static long StorageBytes(long itemsPerDay, long bytesPerItem, int days, int replicas)
    {
        throw new NotImplementedException("todo storage");
    }

    /// <summary>Servers so that none runs above the utilization at peak, plus one spare.</summary>
    public static long ServersNeeded(long peakRps, long rpsPerServer, int maxUtilizationPercent)
    {
        throw new NotImplementedException("todo servers");
    }

    /// <summary>Little's law: requests in flight = throughput × latency.</summary>
    public static long InFlight(long rps, TimeSpan latency)
    {
        throw new NotImplementedException("todo in flight");
    }
}
