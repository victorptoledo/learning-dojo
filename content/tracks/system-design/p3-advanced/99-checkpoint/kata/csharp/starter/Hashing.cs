using System.Buffers.Binary;
using System.Security.Cryptography;
using System.Text;

namespace Dojo;

/// <summary>A stable 64-bit hash: the same text gives the same value on every machine.</summary>
public static class Hashing
{
    /// <summary>The first 8 bytes of the MD5 digest of the UTF-8 text.</summary>
    public static ulong Hash64(string text) =>
        BinaryPrimitives.ReadUInt64BigEndian(MD5.HashData(Encoding.UTF8.GetBytes(text)));
}
