namespace Dojo;

/// <summary>How much a request matters when capacity is short.</summary>
public enum Priority { Critical, Normal, Batch }

public enum Outcome
{
    /// <summary>A cell of the tenant's shard answered.</summary>
    Served,

    /// <summary>Dropped on purpose to protect a shard that is short of cells.</summary>
    Shed,

    /// <summary>No cell of the tenant's shard could answer.</summary>
    Unavailable,
}

public sealed record Request(string Tenant, Priority Priority, string Body);

/// <summary>The result of routing one request; cell and body are null unless it was served.</summary>
public sealed record Response(Outcome Outcome, string? Cell = null, string? Body = null);

/// <summary>What the control plane publishes: the version only goes up.</summary>
public sealed record CellMap(int Version, IReadOnlyList<string> Cells, int ShardSize);

/// <summary>A cell could not serve (it crashed, timed out or refused the connection).</summary>
public class CellDownException(string cell) : Exception($"{cell} cannot serve");

/// <summary>The control plane cannot answer right now.</summary>
public class ControlPlaneDownException() : Exception("the control plane is down");

/// <summary>A full, independent copy of the service serving part of the tenants.</summary>
public interface ICell
{
    /// <summary>Returns the response body, or throws CellDownException.</summary>
    string Handle(Request request);

    /// <summary>True when the cell says it is healthy. May throw CellDownException.</summary>
    bool Ping();
}

/// <summary>The service that publishes cell maps. It is not on the request path.</summary>
public interface IControlPlane
{
    /// <summary>The newest map it has, or ControlPlaneDownException.</summary>
    CellMap Latest();
}
