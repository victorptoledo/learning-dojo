using System.Buffers.Binary;
using System.Diagnostics.CodeAnalysis;
using System.Globalization;
using System.Net;

namespace Dojo;

/// <summary>IPv4 networks such as 10.0.0.0/8.</summary>
public static class Networks
{
    /// <summary>The network, with its host bits cleared, or a FormatException. A bare address is a /32.</summary>
    public static IPNetwork Parse(string text)
    {
        var parts = text.Split('/');
        var prefix = 32;
        if (parts.Length > 2
            || !TryParseAddress(parts[0], out var address)
            || (parts.Length == 2 && !int.TryParse(parts[1], NumberStyles.None, CultureInfo.InvariantCulture, out prefix))
            || prefix > 32)
        {
            throw new FormatException($"not an IPv4 network: {text}");
        }

        var bytes = address.GetAddressBytes();
        var mask = prefix == 0 ? 0 : uint.MaxValue << (32 - prefix); // a shift by 32 does nothing
        BinaryPrimitives.WriteUInt32BigEndian(bytes, BinaryPrimitives.ReadUInt32BigEndian(bytes) & mask);
        return new IPNetwork(new IPAddress(bytes), prefix);
    }

    /// <summary>Whether one of the networks has this address. Anything that is not an IPv4 address is not.</summary>
    public static bool Contain(IEnumerable<IPNetwork> networks, string ip) =>
        TryParseAddress(ip, out var address) && networks.Any(network => network.Contains(address));

    /// <summary>IPAddress also reads IPv6 and "10.1", but it writes them in another way.</summary>
    private static bool TryParseAddress(string text, [NotNullWhen(true)] out IPAddress? address) =>
        IPAddress.TryParse(text, out address) && text.Contains('.') && address.ToString() == text;
}
