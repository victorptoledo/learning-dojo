namespace Dojo;

/// <summary>Sends each tenant to its shuffle shard, with the last good map of the control plane.</summary>
public sealed class CellRouter
{
    public CellRouter(CellMap initial, IControlPlane controlPlane, IReadOnlyDictionary<string, ICell> cells)
    {
        throw new NotImplementedException("todo cell router");
    }

    /// <summary>The map in use.</summary>
    public CellMap Map => throw new NotImplementedException("todo map");

    /// <summary>How many newer maps were not valid.</summary>
    public int RejectedMaps => throw new NotImplementedException("todo rejected maps");

    public bool Panicking => throw new NotImplementedException("todo panicking");

    /// <summary>The ejected cells, sorted by name.</summary>
    public IReadOnlyList<string> Ejected => throw new NotImplementedException("todo ejected");

    /// <summary>Installs the control plane's map if it is newer and valid.</summary>
    public bool Refresh()
    {
        throw new NotImplementedException("todo refresh");
    }

    /// <summary>The tenant's cells, in the order in which they are tried.</summary>
    public IReadOnlyList<string> ShardOf(string tenant)
    {
        throw new NotImplementedException("todo shard of a tenant");
    }

    /// <summary>Checks every cell of the map and ejects the unhealthy ones, unless they are most.</summary>
    public void Probe()
    {
        throw new NotImplementedException("todo probe");
    }

    /// <summary>Serves the request from its tenant's shard, or sheds it.</summary>
    public Response Route(Request request)
    {
        throw new NotImplementedException("todo route");
    }
}
