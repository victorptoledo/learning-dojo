using System.Buffers.Binary;
using System.Security.Cryptography;
using System.Text;

namespace Dojo;

/// <summary>Two stable 64-bit hashes of a text, from its MD5 digest.</summary>
public static class Hashing
{
    /// <summary>The first and the last 8 bytes of the MD5 digest of the UTF-8 text.</summary>
    public static (ulong H1, ulong H2) Hash128(string text)
    {
        ReadOnlySpan<byte> digest = MD5.HashData(Encoding.UTF8.GetBytes(text));
        return (BinaryPrimitives.ReadUInt64BigEndian(digest), BinaryPrimitives.ReadUInt64BigEndian(digest[8..]));
    }
}
