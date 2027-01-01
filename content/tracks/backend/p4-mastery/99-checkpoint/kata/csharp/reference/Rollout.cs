using System.Text;

namespace Dojo;

/// <summary>Decides whether a flag is on for a user.</summary>
public sealed class Rollout(FlagStore flags)
{
    /// <summary>The same user always gets the same answer.</summary>
    public bool Enabled(string flag, string user)
    {
        if (flags.Get(flag) is not { } rule)
        {
            return false;
        }

        var bucket = Crc32.Of(Encoding.UTF8.GetBytes($"{flag}:{user}")) % 100;
        return rule.Allow.Contains(user) || bucket < rule.Percent;
    }
}
