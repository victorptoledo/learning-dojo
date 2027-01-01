namespace Dojo;

/// <summary>Roles grant permissions; a role also has every permission of the roles it inherits.</summary>
public sealed class Rbac
{
    private readonly Dictionary<string, HashSet<string>> effective = [];

    public Rbac(
        IReadOnlyDictionary<string, IReadOnlySet<string>> permissionsByRole,
        IReadOnlyDictionary<string, IReadOnlySet<string>> inherits)
    {
        foreach (var role in permissionsByRole.Keys.Union(inherits.Keys))
        {
            effective[role] = Resolve(role, []);
        }

        HashSet<string> Resolve(string role, IReadOnlyList<string> path)
        {
            if (path.Contains(role))
            {
                throw new ArgumentException($"role inheritance cycle: {string.Join(" -> ", [.. path, role])}", nameof(inherits));
            }

            HashSet<string> permissions = [.. permissionsByRole.GetValueOrDefault(role) ?? new HashSet<string>()];
            foreach (var parent in inherits.GetValueOrDefault(role) ?? new HashSet<string>())
            {
                permissions.UnionWith(Resolve(parent, [.. path, role]));
            }

            return permissions;
        }
    }

    /// <summary>True if any of the roles grants the permission.</summary>
    public bool Allows(IEnumerable<string> roles, string permission)
    {
        string[] granting = [permission, permission.Split(':')[0] + ":*"];
        return roles.Any(role => effective.TryGetValue(role, out var granted) && granted.Overlaps(granting));
    }
}
