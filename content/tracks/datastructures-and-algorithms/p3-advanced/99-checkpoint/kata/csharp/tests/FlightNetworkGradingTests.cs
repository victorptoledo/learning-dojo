using Xunit;

namespace Dojo.Tests;

public class FlightNetworkGradingTests
{
    private const double Seconds = 6;

    /// <summary>A code of this length for an index: 0 → AAAAA, 1 → AAAAB, ...</summary>
    private static string Code(int index, int length)
    {
        var letters = new char[length];
        for (var i = length - 1; i >= 0; i--)
        {
            letters[i] = (char)('A' + index % 26);
            index /= 26;
        }
        return new string(letters);
    }

    private static string[] Codes(int size, int length, int step = 1) =>
        [.. Enumerable.Range(0, size).Select(i => Code(step * i, length))];

    private static string Pick(Random random, string[] names) => names[random.Next(names.Length)];

    private static FlightNetwork Network(params IEnumerable<(string From, string To, int Price)> routes)
    {
        var net = new FlightNetwork();
        foreach (var (from, to, price) in routes)
        {
            net.AddRoute(from, to, price);
        }
        return net;
    }

    // ---- slow references on small networks ----

    private static bool SlowConnected(List<(string From, string To, int Price)> routes, string a, string b)
    {
        var region = new HashSet<string> { a };
        for (var round = 0; round < routes.Count; round++)
        {
            foreach (var (from, to, _) in routes.Where(r => region.Contains(r.From) || region.Contains(r.To)))
            {
                region.UnionWith([from, to]);
            }
        }
        return region.Contains(b);
    }

    /// <summary>The cheapest walk, by trying every walk.</summary>
    private static long? SlowWithin(List<(string From, string To, int Price)> routes, string at, string target, int flights)
    {
        long? here = at == target ? 0 : null;
        return flights == 0
            ? here
            : routes.Where(route => route.From == at)
                .Select(route => route.Price + SlowWithin(routes, route.To, target, flights - 1))
                .Append(here)
                .Min();
    }

    /// <summary>Prim's algorithm, looking at every route in every step.</summary>
    private static long SlowNetwork(string[] names, List<(string From, string To, int Price)> routes)
    {
        var joined = new HashSet<string> { names[0] };
        var total = 0L;
        while (joined.Count < names.Length)
        {
            var leaving = routes.Where(r => joined.Contains(r.From) != joined.Contains(r.To)).ToList();
            if (leaving.Count == 0)
            {
                return -1;
            }
            var (from, to, price) = leaving.MinBy(route => route.Price);
            joined.UnionWith([from, to]);
            total += price;
        }
        return total;
    }

    [Fact]
    public void Every_answer_matches_slow_references_on_random_networks()
    {
        var random = new Random(31);
        for (var round = 0; round < 300; round++)
        {
            var size = random.Next(2, 7);
            string[] names =
                [.. Enumerable.Range(0, size).Select(_ => Code(random.Next(27), random.Next(1, 4))).Distinct()];
            var net = new FlightNetwork();
            var routes = new List<(string From, string To, int Price)>();
            Array.ForEach(names, net.AddAirport);
            for (var i = random.Next(2 * size); i > 0; i--)
            {
                var (a, b) = (Pick(random, names), Pick(random, names));
                if (a == b)
                {
                    continue;
                }
                var price = random.Next(4) == 0 ? 0 : random.Next(30);
                net.AddRoute(a, b, price);
                routes.Add((a, b, price));
                var (x, y) = (Pick(random, names), Pick(random, names));
                Assert.Equal(SlowConnected(routes, x, y), net.Connected(x, y));
            }
            for (var i = 0; i < 6; i++)
            {
                var (a, b, flights) = (Pick(random, names), Pick(random, names), random.Next(4));
                Assert.Equal(SlowWithin(routes, a, b, names.Length - 1) ?? -1, net.Cheapest(a, b));
                Assert.Equal(SlowWithin(routes, a, b, flights) ?? -1, net.CheapestWithin(a, b, flights));
            }
            Assert.Equal(SlowNetwork(names, routes), net.NetworkCost());
            Assert.All(["", names[0][..1], names[0]], prefix =>
            {
                var limit = random.Next(4);
                var expected = names.Where(name => name.StartsWith(prefix, StringComparison.Ordinal))
                    .OrderByDescending(name => routes.Count(route => route.From == name || route.To == name))
                    .ThenBy(name => name, StringComparer.Ordinal)
                    .Take(limit);
                Assert.Equal(expected, net.Suggest(prefix, limit));
            });
        }
    }

    [Fact]
    public void The_flight_limit_counts_flights_not_the_cheapest_path_found_first()
    {
        var net = Network(("A", "B", 1), ("B", "C", 1), ("C", "D", 1), ("A", "C", 5));
        // The cheapest way to C has two flights; within two flights to D, C must be reached in one.
        Assert.Equal(3, net.Cheapest("A", "D"));
        Assert.Equal(-1, net.CheapestWithin("A", "D", 1));
        Assert.Equal(6, net.CheapestWithin("A", "D", 2));
        Assert.Equal(3, net.CheapestWithin("A", "D", 3));
        Assert.Equal(0, net.CheapestWithin("A", "A", 0));
        Assert.Equal(-1, net.CheapestWithin("A", "B", 0));
    }

    [Theory]
    [InlineData(1, 100)]
    [InlineData(2, 100)]
    [InlineData(3, 100)]
    [InlineData(4, 4)]
    [InlineData(int.MaxValue, 4)]
    public void One_round_adds_at_most_one_flight_whatever_the_order_of_the_routes(int limit, long expected)
    {
        var net = Network(("A", "B", 1), ("B", "C", 1), ("C", "D", 1), ("D", "E", 1), ("A", "E", 100));
        Assert.Equal(expected, net.CheapestWithin("A", "E", limit));
    }

    [Fact]
    public void Parallel_routes_zero_prices_and_one_way_routes()
    {
        var net = Network(("A", "B", 9), ("A", "B", 4), ("B", "C", 0), ("C", "A", 0));
        Assert.Equal(4, net.Cheapest("A", "C"));
        Assert.Equal(0, net.Cheapest("B", "A"));
        Assert.Equal(0, net.Cheapest("C", "C"));
        Assert.Equal(0, net.NetworkCost());
        Assert.Equal(["A", "B", "C"], net.Suggest("", 10));
        Assert.Empty(net.Suggest("Z", 3));
        Assert.Empty(net.Suggest("A", 0));
        Assert.Equal(4_000_000_000, Network(("A", "B", 2_000_000_000), ("B", "C", 2_000_000_000)).Cheapest("A", "C"));
    }

    [Fact]
    public void Networks_of_one_airport_or_none()
    {
        var net = new FlightNetwork();
        Assert.Equal(0, net.NetworkCost());
        net.AddAirport("SOLO");
        net.AddAirport("SOLO");
        Assert.Equal(0, net.NetworkCost());
        Assert.True(net.Connected("SOLO", "SOLO"));
        Assert.Equal(0, net.Cheapest("SOLO", "SOLO"));
        Assert.Equal(["SOLO"], net.Suggest("SO", 2));
        net.AddAirport("DUO");
        Assert.Equal(-1, net.NetworkCost());
        Assert.False(net.Connected("SOLO", "DUO"));
    }

    [Fact]
    public void Bad_input_is_refused()
    {
        var net = Network(("LIS", "MAD", 1));
        Assert.All([null!, "", "lis", "L1S", "ABCDEFGHI", "LÍS", " LIS", "LIS\n"], (string bad) =>
        {
            Assert.ThrowsAny<ArgumentException>(() => net.AddAirport(bad));
            Assert.ThrowsAny<ArgumentException>(() => net.AddRoute(bad, "LIS", 1));
        });
        Assert.ThrowsAny<ArgumentException>(() => net.Connected("LIS", "OPO"));
        Assert.ThrowsAny<ArgumentException>(() => net.Cheapest("OPO", "LIS"));
        Assert.ThrowsAny<ArgumentException>(() => net.CheapestWithin("LIS", "OPO", 2));
        Assert.ThrowsAny<ArgumentException>(() => net.CheapestWithin("LIS", "MAD", -1));
        Assert.ThrowsAny<ArgumentException>(() => net.Suggest("l", 3));
        Assert.ThrowsAny<ArgumentException>(() => net.Suggest(null!, 3));
        Assert.ThrowsAny<ArgumentException>(() => net.Suggest("L", -1));
        // a refused route leaves nothing behind
        Assert.ThrowsAny<ArgumentException>(() => net.AddRoute("OPO", "OPO", 1));
        Assert.ThrowsAny<ArgumentException>(() => net.AddRoute("OPO", "FAO", -1));
        Assert.ThrowsAny<ArgumentException>(() => net.AddRoute("OPO", "fao", 1));
        Assert.ThrowsAny<ArgumentException>(() => net.Cheapest("OPO", "LIS"));
        Assert.Equal(1, net.NetworkCost());
    }

    // ---- scale ----

    [Fact]
    public void Regions_answer_while_routes_arrive()
    {
        const int Size = 200_000;
        var random = new Random(7);
        var names = Codes(Size, 4);
        Limit.Within(Seconds, () =>
        {
            var net = new FlightNetwork();
            Array.ForEach(names, net.AddAirport);
            for (var i = 0; i < Size; i++)
            {
                // a long chain first (deep trees without union by size), then random routes
                var (a, b) = i < Size / 2 ? (names[i], names[i + 1]) : (Pick(random, names), Pick(random, names));
                if (a != b)
                {
                    net.AddRoute(a, b, 1);
                }
                net.Connected(Pick(random, names), Pick(random, names));
            }
            Assert.True(net.Connected(names[0], names[Size / 2]));
        });
    }

    private static IEnumerable<(string From, string To, int Price)> BigRoutes(int seed, string[] names, int extra)
    {
        var random = new Random(seed);
        for (var i = 1; i < names.Length; i++)
        {
            yield return (names[i - 1], names[i], 1_000); // everything is reachable
        }
        for (var i = 0; i < extra; i++)
        {
            var (a, b) = (Pick(random, names), Pick(random, names));
            if (a != b)
            {
                yield return (a, b, random.Next(1, 501));
            }
        }
    }

    [Fact]
    public void Cheapest_fares_and_flight_limits_on_a_large_network()
    {
        var random = new Random(12);
        var names = Codes(50_000, 5);
        var net = Network(BigRoutes(11, names, 300_000));
        Limit.Within(Seconds, () =>
        {
            for (var i = 0; i < 10; i++)
            {
                var (a, b) = (Pick(random, names), Pick(random, names));
                var (best, few, more) = (net.Cheapest(a, b), net.CheapestWithin(a, b, 3), net.CheapestWithin(a, b, 8));
                Assert.True(best >= 0 && (more == -1 || best <= more), $"{a} → {b}: {best} but {more} within 8");
                Assert.True(few == -1 || (more != -1 && more <= few), $"{a} → {b}: {few} within 3 but {more} within 8");
            }
        });
    }

    [Fact]
    public void A_huge_flight_limit_on_a_long_chain()
    {
        var names = Codes(60_000, 4);
        Limit.Within(Seconds, () =>
        {
            var net = Network(names.Zip(names.Skip(1), (a, b) => (a, b, 2)));
            Assert.Equal(119_998, net.CheapestWithin(names[0], names[^1], int.MaxValue));
            Assert.Equal(119_998, net.CheapestWithin(names[0], names[^1], 59_999));
            Assert.Equal(-1, net.CheapestWithin(names[0], names[^1], 59_998));
            Assert.Equal(-1, net.CheapestWithin(names[0], names[^1], 50));
        });
    }

    [Fact]
    public void Network_cost_on_a_large_network()
    {
        var names = Codes(60_000, 5);
        Limit.Within(Seconds, () =>
        {
            var net = Network(BigRoutes(31, names, 300_000));
            var first = net.NetworkCost();
            Assert.True(first > 0);
            net.AddRoute(names[0], names[^1], 0);
            Assert.True(net.NetworkCost() <= first);
        });
    }

    [Fact]
    public void Network_cost_matches_prim_on_a_medium_network()
    {
        var names = Codes(500, 5);
        var routes = BigRoutes(41, names, 2_000).ToList();
        Assert.Equal(SlowNetwork(names, routes), Network(routes).NetworkCost());
    }

    [Fact]
    public void Suggestions_only_look_below_the_prefix()
    {
        var random = new Random(51);
        var names = Codes(140_000, 5, step: 3);
        Limit.Within(Seconds, () =>
        {
            var net = new FlightNetwork();
            Array.ForEach(names, net.AddAirport);
            for (var i = 0; i < 60_000; i++)
            {
                net.AddRoute(names[i], names[random.Next(i + 1, names.Length)], 1);
            }
            for (var i = 0; i < 30_000; i++)
            {
                var prefix = Pick(random, names)[..3];
                var found = net.Suggest(prefix, 5);
                Assert.True(found.Count > 0 && found.All(name => name.StartsWith(prefix, StringComparison.Ordinal)));
            }
        });
    }
}
