namespace Dojo;

/// <summary>Decides whether a flag is on for a user.</summary>
public sealed class Rollout(FlagStore flags)
{
    private readonly FlagStore flags = flags;

    /// <summary>The same user always gets the same answer.</summary>
    public bool Enabled(string flag, string user)
    {
        throw new NotImplementedException("todo look at the flag, its allow list and the bucket of the user");
    }
}
