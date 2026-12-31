using System.Collections.Immutable;

namespace Dojo;

/// <summary>The code length of each byte value, the number of bits written and the packed bits.</summary>
public sealed record Archive(ImmutableArray<int> Lengths, long BitCount, ImmutableArray<byte> Bits);
