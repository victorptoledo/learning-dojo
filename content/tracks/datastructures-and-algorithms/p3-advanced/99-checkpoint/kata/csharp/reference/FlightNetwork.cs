namespace Dojo;

/// <summary>Airports joined by one-way routes, each with a price.</summary>
public sealed class FlightNetwork
{
    private readonly Dictionary<string, Airport> airports = [];
    private readonly List<(Airport From, Airport To, int Price)> routes = [];
    private readonly UnionFind regions = new();
    private readonly Dictionary<string, List<Airport>> byPrefix = []; // a flat trie

    /// <summary>Adds an airport without routes; adding a known one does nothing.</summary>
    public void AddAirport(string code)
    {
        CheckCode(code);
        GetOrAdd(code);
    }

    /// <summary>Adds a one-way route, and its airports when they are new.</summary>
    public void AddRoute(string from, string to, int price)
    {
        CheckCode(from);
        CheckCode(to);
        ArgumentOutOfRangeException.ThrowIfNegative(price);
        if (from == to)
        {
            throw new ArgumentException($"a route joins two different airports, not {from} twice");
        }
        var (a, b) = (GetOrAdd(from), GetOrAdd(to));
        routes.Add((a, b, price));
        a.Outgoing.Add((b, price));
        a.Degree++;
        b.Degree++;
        regions.Union(a.Id, b.Id);
    }

    /// <summary>Whether a chain of routes, in either direction, joins the airports.</summary>
    public bool Connected(string a, string b)
    {
        return regions.Find(Known(a).Id) == regions.Find(Known(b).Id);
    }

    /// <summary>The lowest total price from one airport to another, or -1.</summary>
    public long Cheapest(string from, string to)
    {
        var (source, target) = (Known(from), Known(to));
        var best = new Dictionary<Airport, long> { [source] = 0 };
        var queue = new PriorityQueue<Airport, long>();
        queue.Enqueue(source, 0);
        while (queue.TryDequeue(out var airport, out var soFar))
        {
            if (airport == target)
            {
                return soFar;
            }
            if (soFar > best[airport])
            {
                continue; // an outdated entry
            }
            foreach (var (neighbour, price) in airport.Outgoing)
            {
                var candidate = soFar + price;
                if (candidate < best.GetValueOrDefault(neighbour, long.MaxValue))
                {
                    best[neighbour] = candidate;
                    queue.Enqueue(neighbour, candidate);
                }
            }
        }
        return -1;
    }

    /// <summary>The lowest total price with at most this number of flights, or -1.</summary>
    public long CheapestWithin(string from, string to, int maxFlights)
    {
        var (source, target) = (Known(from), Known(to));
        ArgumentOutOfRangeException.ThrowIfNegative(maxFlights);
        var best = new Dictionary<Airport, long> { [source] = 0 };
        var latest = new Dictionary<Airport, long>(best); // what the last round made cheaper
        for (var flights = 0; flights < maxFlights && latest.Count > 0; flights++)
        {
            var improved = new Dictionary<Airport, long>(); // apart: each round adds one flight only
            foreach (var (airport, soFar) in latest)
            {
                foreach (var (neighbour, price) in airport.Outgoing)
                {
                    var known = improved.GetValueOrDefault(neighbour, best.GetValueOrDefault(neighbour, long.MaxValue));
                    if (soFar + price < known)
                    {
                        improved[neighbour] = soFar + price;
                    }
                }
            }
            foreach (var (airport, price) in improved)
            {
                best[airport] = price;
            }
            latest = improved;
        }
        return best.GetValueOrDefault(target, -1);
    }

    /// <summary>The codes with this prefix, the most routes first, then by code.</summary>
    public IReadOnlyList<string> Suggest(string prefix, int limit)
    {
        if (prefix != "")
        {
            CheckCode(prefix);
        }
        ArgumentOutOfRangeException.ThrowIfNegative(limit);
        return
        [
            .. byPrefix.GetValueOrDefault(prefix, [])
                .OrderByDescending(airport => airport.Degree)
                .ThenBy(airport => airport.Code, StringComparer.Ordinal)
                .Take(limit)
                .Select(airport => airport.Code),
        ];
    }

    /// <summary>The lowest total price of routes, both ways, that join every airport, or -1.</summary>
    public long NetworkCost()
    {
        if (regions.Sets > 1)
        {
            return -1;
        }
        var joined = new UnionFind();
        foreach (var _ in airports)
        {
            joined.Add();
        }
        return routes
            .OrderBy(route => route.Price)
            .Where(route => joined.Union(route.From.Id, route.To.Id))
            .Sum(route => (long)route.Price);
    }

    private static void CheckCode(string code)
    {
        ArgumentNullException.ThrowIfNull(code);
        if (code.Length is < 1 or > 8 || !code.All(char.IsAsciiLetterUpper))
        {
            throw new ArgumentException($"not an airport code: \"{code}\"");
        }
    }

    private Airport Known(string code) =>
        airports.GetValueOrDefault(code) ?? throw new ArgumentException($"unknown airport {code}");

    private Airport GetOrAdd(string code)
    {
        if (airports.TryGetValue(code, out var airport))
        {
            return airport;
        }
        airport = new Airport(airports.Count, code);
        airports[code] = airport;
        regions.Add();
        for (var end = 0; end <= code.Length; end++)
        {
            var prefix = code[..end];
            if (!byPrefix.TryGetValue(prefix, out var below))
            {
                byPrefix[prefix] = below = [];
            }
            below.Add(airport);
        }
        return airport;
    }

    private sealed class Airport(int id, string code)
    {
        public int Id { get; } = id;

        public string Code { get; } = code;

        /// <summary>The number of routes, in or out.</summary>
        public int Degree { get; set; }

        public List<(Airport To, int Price)> Outgoing { get; } = [];
    }

    /// <summary>Disjoint sets that can grow, with path compression and union by size.</summary>
    private sealed class UnionFind
    {
        private readonly List<int> parent = [];
        private readonly List<int> size = [];

        public int Sets { get; private set; }

        public void Add()
        {
            parent.Add(parent.Count);
            size.Add(1);
            Sets++;
        }

        public int Find(int x)
        {
            var root = x;
            while (parent[root] != root)
            {
                root = parent[root];
            }
            while (parent[x] != root)
            {
                (parent[x], x) = (root, parent[x]);
            }
            return root;
        }

        public bool Union(int a, int b)
        {
            var (large, small) = (Find(a), Find(b));
            if (large == small)
            {
                return false;
            }
            if (size[large] < size[small])
            {
                (large, small) = (small, large);
            }
            parent[small] = large;
            size[large] += size[small];
            Sets--;
            return true;
        }
    }
}
