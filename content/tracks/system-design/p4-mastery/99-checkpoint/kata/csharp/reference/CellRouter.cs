namespace Dojo;

/// <summary>Sends each tenant to its shuffle shard, with the last good map of the control plane.</summary>
public sealed class CellRouter
{
    private readonly IControlPlane controlPlane;
    private readonly Dictionary<string, ICell> cells;
    private HashSet<string> ejected = [];

    public CellRouter(CellMap initial, IControlPlane controlPlane, IReadOnlyDictionary<string, ICell> cells)
    {
        this.controlPlane = controlPlane;
        this.cells = new Dictionary<string, ICell>(cells);
        Map = IsValid(initial) ? initial : throw new ArgumentException("the initial cell map is not valid");
    }

    /// <summary>The map in use.</summary>
    public CellMap Map { get; private set; }

    /// <summary>How many newer maps were not valid.</summary>
    public int RejectedMaps { get; private set; }

    public bool Panicking { get; private set; }

    /// <summary>The ejected cells, sorted by name.</summary>
    public IReadOnlyList<string> Ejected => [.. ejected.Order(StringComparer.Ordinal)];

    /// <summary>Installs the control plane's map if it is newer and valid.</summary>
    public bool Refresh()
    {
        CellMap latest;
        try
        {
            latest = controlPlane.Latest();
        }
        catch (ControlPlaneDownException)
        {
            return false;
        }
        if (latest.Version <= Map.Version)
        {
            return false;
        }
        if (!IsValid(latest))
        {
            RejectedMaps++;
            return false;
        }
        Map = latest;
        ejected.IntersectWith(latest.Cells);
        return true;
    }

    /// <summary>The tenant's cells, in the order in which they are tried.</summary>
    public IReadOnlyList<string> ShardOf(string tenant)
    {
        return [.. Map.Cells
            .OrderBy(cell => Hashing.Hash64($"{tenant}|{cell}"))
            .ThenBy(cell => cell, StringComparer.Ordinal)
            .Take(Map.ShardSize)];
    }

    /// <summary>Checks every cell of the map and ejects the unhealthy ones, unless they are most.</summary>
    public void Probe()
    {
        var unhealthy = Map.Cells.Where(name => !IsHealthy(cells[name])).ToHashSet();
        Panicking = unhealthy.Count * 2 > Map.Cells.Count;
        ejected = Panicking ? [] : unhealthy;
    }

    /// <summary>Serves the request from its tenant's shard, or sheds it.</summary>
    public Response Route(Request request)
    {
        var shard = ShardOf(request.Tenant);
        var available = shard.Where(cell => !ejected.Contains(cell)).ToList();
        var shed = Panicking
            ? request.Priority != Priority.Critical
            : available.Count < shard.Count && request.Priority == Priority.Batch;
        if (shed)
        {
            return new Response(Outcome.Shed);
        }
        foreach (var name in available)
        {
            try
            {
                return new Response(Outcome.Served, name, cells[name].Handle(request));
            }
            catch (CellDownException)
            {
                // the next cell of the shard, never one outside it
            }
        }
        return new Response(Outcome.Unavailable);
    }

    private static bool IsHealthy(ICell cell)
    {
        try
        {
            return cell.Ping();
        }
        catch (CellDownException)
        {
            return false;
        }
    }

    private bool IsValid(CellMap map) =>
        map.Version >= 1
        && map.Cells.Distinct().Count() == map.Cells.Count
        && map.Cells.All(cells.ContainsKey)
        && map.ShardSize >= 1
        && map.ShardSize <= map.Cells.Count;
}
