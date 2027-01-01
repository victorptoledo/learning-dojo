namespace Dojo;

/// <summary>The state of the machine after the program halted, and what it cost to get there.</summary>
public sealed record Result(
    IReadOnlyList<short> Registers,
    SortedDictionary<ushort, short> Memory,
    int Cycles,
    int Instructions,
    int CacheHits,
    int CacheMisses,
    IReadOnlyList<int> Trace);

/// <summary>The program did something the machine cannot do.</summary>
public sealed class MachineException(string message) : Exception(message);
