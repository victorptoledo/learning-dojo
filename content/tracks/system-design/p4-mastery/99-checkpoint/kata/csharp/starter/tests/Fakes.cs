namespace Dojo.Tests;

/// <summary>A cell that can be down, fail its health check, or crash on a poison request.</summary>
internal sealed class FakeCell(string name) : ICell
{
    public bool Down { get; set; }

    public bool FailsPing { get; set; }

    public int Pings { get; private set; }

    public List<Request> Handled { get; } = [];

    public string Handle(Request request)
    {
        Handled.Add(request);
        Down |= request.Body.Contains("poison");
        return Down ? throw new CellDownException(name) : $"{name}:{request.Body}";
    }

    public bool Ping()
    {
        Pings++;
        return Down ? throw new CellDownException(name) : !FailsPing;
    }
}

/// <summary>Publishes whatever the test sets, and counts the calls. Without a map, it is down.</summary>
internal sealed class FakeControlPlane : IControlPlane
{
    public CellMap? Next { get; set; }

    public int Calls { get; private set; }

    public CellMap Latest()
    {
        Calls++;
        return Next ?? throw new ControlPlaneDownException();
    }
}
