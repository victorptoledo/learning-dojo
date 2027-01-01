using System.Collections.Concurrent;

namespace Dojo;

/// <summary>On for Percent% of the users, and always on for the users in Allow.</summary>
public sealed record Flag(int Percent, IReadOnlySet<string> Allow);

/// <summary>The feature flags, as a flag service would hold them. Operators change them at run time.</summary>
public sealed class FlagStore
{
    public const string SagaCheckout = "saga-checkout";

    private readonly ConcurrentDictionary<string, Flag> flags = new();

    public FlagStore() => Set(SagaCheckout, 0);

    public Flag? Get(string name) => flags.GetValueOrDefault(name);

    public void Set(string name, int percent, params string[] allow) =>
        flags[name] = new Flag(percent, allow.ToHashSet());
}
