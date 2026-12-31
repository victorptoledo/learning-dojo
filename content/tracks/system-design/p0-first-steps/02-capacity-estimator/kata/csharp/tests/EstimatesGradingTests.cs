using Xunit;

namespace Dojo.Tests;

public class EstimatesGradingTests
{
    [Fact]
    public void Requests_per_second_round_up()
    {
        Assert.Equal(2315, Estimates.RequestsPerSecond(10_000_000, 20));
        Assert.Equal(1, Estimates.RequestsPerSecond(1, 1));
        Assert.Equal(0, Estimates.RequestsPerSecond(0, 50));
        Assert.Equal(1, Estimates.RequestsPerSecond(86_400, 1));
        Assert.Equal(2, Estimates.RequestsPerSecond(86_401, 1));
        Assert.ThrowsAny<ArgumentException>(() => Estimates.RequestsPerSecond(-1, 1));
    }

    [Fact]
    public void The_peak_is_the_average_times_the_factor_rounded_up()
    {
        Assert.Equal(6945, Estimates.Peak(2315, 3));
        Assert.Equal(4, Estimates.Peak(3, 1.2));
        Assert.Equal(10, Estimates.Peak(10, 1));
        Assert.ThrowsAny<ArgumentException>(() => Estimates.Peak(10, 0.5));
    }

    [Fact]
    public void Storage_counts_every_replica_and_refuses_to_overflow()
    {
        Assert.Equal(5_000_000L * 2_000_000 * 365 * 3, Estimates.StorageBytes(5_000_000, 2_000_000, 365, 3));
        Assert.Equal(0, Estimates.StorageBytes(0, 2_000_000, 365, 3));
        Assert.Throws<OverflowException>(() => Estimates.StorageBytes(long.MaxValue / 2, 3, 1, 1));
        Assert.ThrowsAny<ArgumentException>(() => Estimates.StorageBytes(-1, 10, 1, 1));
    }

    [Fact]
    public void Servers_keep_headroom_and_one_spare()
    {
        Assert.Equal(11, Estimates.ServersNeeded(7000, 1000, 70));
        Assert.Equal(8, Estimates.ServersNeeded(7000, 1000, 100));
        Assert.Equal(2, Estimates.ServersNeeded(1, 1000, 50));
        Assert.Equal(1, Estimates.ServersNeeded(0, 1000, 50));
        Assert.ThrowsAny<ArgumentException>(() => Estimates.ServersNeeded(100, 0, 50));
        Assert.ThrowsAny<ArgumentException>(() => Estimates.ServersNeeded(100, 10, 0));
        Assert.ThrowsAny<ArgumentException>(() => Estimates.ServersNeeded(100, 10, 101));
    }

    [Fact]
    public void Littles_law_gives_the_requests_in_flight()
    {
        Assert.Equal(100, Estimates.InFlight(2000, TimeSpan.FromMilliseconds(50)));
        Assert.Equal(1400, Estimates.InFlight(7000, TimeSpan.FromMilliseconds(200)));
        Assert.Equal(1, Estimates.InFlight(3, TimeSpan.FromMilliseconds(1)));
        Assert.Equal(0, Estimates.InFlight(0, TimeSpan.FromSeconds(1)));
        Assert.ThrowsAny<ArgumentException>(() => Estimates.InFlight(1, TimeSpan.FromSeconds(-1)));
    }

    [Fact]
    public void Serial_components_multiply()
    {
        Assert.Equal(0.9999 * 0.999 * 0.9995, Availability.Serial(0.9999, 0.999, 0.9995), 1e-12);
        Assert.Equal(0.999, Availability.Serial(0.999), 1e-12);
        Assert.ThrowsAny<ArgumentException>(() => Availability.Serial());
        Assert.ThrowsAny<ArgumentException>(() => Availability.Serial(0.99, 99.9));
    }

    [Fact]
    public void Parallel_copies_multiply_the_unavailability()
    {
        Assert.Equal(0.9999, Availability.Parallel(0.99, 2), 1e-12);
        Assert.Equal(0.999, Availability.Parallel(0.9, 3), 1e-12);
        Assert.Equal(0.95, Availability.Parallel(0.95, 1), 1e-12);
        Assert.ThrowsAny<ArgumentException>(() => Availability.Parallel(0.99, 0));
        Assert.ThrowsAny<ArgumentException>(() => Availability.Parallel(-0.1, 2));
    }

    [Fact]
    public void Downtime_per_year_for_the_usual_nines()
    {
        Assert.Equal(new TimeSpan(8, 45, 36), Availability.DowntimePerYear(0.999));
        Assert.Equal(TimeSpan.FromSeconds(3154), Availability.DowntimePerYear(0.9999));
        Assert.Equal(TimeSpan.FromDays(365), Availability.DowntimePerYear(0));
        Assert.Equal(TimeSpan.Zero, Availability.DowntimePerYear(1));
        Assert.ThrowsAny<ArgumentException>(() => Availability.DowntimePerYear(1.5));
    }
}
