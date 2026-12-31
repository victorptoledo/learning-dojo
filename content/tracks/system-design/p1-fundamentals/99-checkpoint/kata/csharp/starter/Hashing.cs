using System.Buffers.Binary;
using System.Security.Cryptography;
using System.Text;

namespace Dojo;

/// <summary>Stable hashes from the MD5 digest of a text.</summary>
public static class Hashing
{
    /// <summary>The first 8 bytes of the digest.</summary>
    public static ulong Hash64(string text) => Hash128(text).H1;

    /// <summary>The first and the last 8 bytes of the digest.</summary>
    public static (ulong H1, ulong H2) Hash128(string text)
    {
        ReadOnlySpan<byte> digest = MD5.HashData(Encoding.UTF8.GetBytes(text));
        return (BinaryPrimitives.ReadUInt64BigEndian(digest), BinaryPrimitives.ReadUInt64BigEndian(digest[8..]));
    }
}
