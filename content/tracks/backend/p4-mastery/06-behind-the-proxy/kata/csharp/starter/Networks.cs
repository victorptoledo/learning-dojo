using System.Net;

namespace Dojo;

/// <summary>IPv4 networks such as 10.0.0.0/8.</summary>
public static class Networks
{
    /// <summary>The network, with its host bits cleared, or a FormatException. A bare address is a /32.</summary>
    public static IPNetwork Parse(string text)
    {
        throw new NotImplementedException("todo parse the network, and refuse anything that is not one");
    }

    /// <summary>Whether one of the networks has this address. Anything that is not an IPv4 address is not.</summary>
    public static bool Contain(IEnumerable<IPNetwork> networks, string ip) =>
        throw new NotImplementedException("todo look for the address in every network");
}
