namespace Dojo;

/// <summary>Bytes that are not UTF-8, with the offset of the problem.</summary>
public sealed class MalformedUtf8Exception(string problem, int offset) : Exception($"{problem} at offset {offset}")
{
    public int Offset { get; } = offset;
}
