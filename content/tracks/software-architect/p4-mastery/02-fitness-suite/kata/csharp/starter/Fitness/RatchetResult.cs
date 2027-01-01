namespace Dojo.Fitness;

/// <summary>What a ratchet run found. Do not change it.</summary>
public sealed record RatchetResult(IReadOnlyList<string> NewViolations, IReadOnlyList<string> Fixed)
{
    public bool Passes => NewViolations.Count == 0;
}
