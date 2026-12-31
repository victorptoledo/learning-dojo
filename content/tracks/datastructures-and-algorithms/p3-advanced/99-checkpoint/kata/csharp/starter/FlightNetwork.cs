namespace Dojo;

/// <summary>Airports joined by one-way routes, each with a price.</summary>
public sealed class FlightNetwork
{
    /// <summary>Adds an airport without routes; adding a known one does nothing.</summary>
    public void AddAirport(string code)
    {
        throw new NotImplementedException("todo add airport");
    }

    /// <summary>Adds a one-way route, and its airports when they are new.</summary>
    public void AddRoute(string from, string to, int price)
    {
        throw new NotImplementedException("todo add route");
    }

    /// <summary>Whether a chain of routes, in either direction, joins the airports.</summary>
    public bool Connected(string a, string b)
    {
        throw new NotImplementedException("todo connected");
    }

    /// <summary>The lowest total price from one airport to another, or -1.</summary>
    public long Cheapest(string from, string to)
    {
        throw new NotImplementedException("todo cheapest");
    }

    /// <summary>The lowest total price with at most this number of flights, or -1.</summary>
    public long CheapestWithin(string from, string to, int maxFlights)
    {
        throw new NotImplementedException("todo cheapest within");
    }

    /// <summary>The codes with this prefix, the most routes first, then by code.</summary>
    public IReadOnlyList<string> Suggest(string prefix, int limit)
    {
        throw new NotImplementedException("todo suggest");
    }

    /// <summary>The lowest total price of routes, both ways, that join every airport, or -1.</summary>
    public long NetworkCost()
    {
        throw new NotImplementedException("todo network cost");
    }
}
