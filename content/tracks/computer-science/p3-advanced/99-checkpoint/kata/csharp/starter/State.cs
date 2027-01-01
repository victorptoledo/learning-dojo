using System.Collections.Immutable;

namespace Dojo;

/// <summary>
/// One global state: every thread's program counter and registers, the shared variables, and which
/// thread holds each lock that is taken.
/// </summary>
public sealed class State : IEquatable<State>
{
    /// <summary>A dictionary to start from: no registers, no variables or no locks.</summary>
    public static readonly ImmutableSortedDictionary<string, int> NoValues =
        ImmutableSortedDictionary.Create<string, int>(StringComparer.Ordinal);

    private readonly string key;

    public State(
        ImmutableArray<int> pcs,
        ImmutableArray<ImmutableSortedDictionary<string, int>> registers,
        ImmutableSortedDictionary<string, int> shared,
        ImmutableSortedDictionary<string, int> holders)
    {
        (Pcs, Registers, Shared, Holders) = (pcs, registers, shared, holders);
        key = string.Join(";", [string.Join(",", pcs), .. registers.Select(Describe), Describe(shared), Describe(holders)]);

        static string Describe(ImmutableSortedDictionary<string, int> values) =>
            string.Join(",", values.Select(entry => $"{entry.Key}={entry.Value}"));
    }

    public ImmutableArray<int> Pcs { get; }

    public ImmutableArray<ImmutableSortedDictionary<string, int>> Registers { get; }

    public ImmutableSortedDictionary<string, int> Shared { get; }

    public ImmutableSortedDictionary<string, int> Holders { get; }

    /// <summary>The value of a register; registers start at 0.</summary>
    public int Register(int thread, string name) => Registers[thread].GetValueOrDefault(name);

    public bool Equals(State? other) => other is not null && key == other.key;

    public override bool Equals(object? obj) => Equals(obj as State);

    public override int GetHashCode() => key.GetHashCode();

    public override string ToString() => key;
}
