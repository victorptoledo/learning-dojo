namespace Dojo;

/// <summary>Roles grant permissions; a role also has every permission of the roles it inherits.</summary>
public sealed class Rbac
{
    public Rbac(
        IReadOnlyDictionary<string, IReadOnlySet<string>> permissionsByRole,
        IReadOnlyDictionary<string, IReadOnlySet<string>> inherits)
    {
        throw new NotImplementedException("todo ");
    }

    /// <summary>True if any of the roles grants the permission.</summary>
    public bool Allows(IEnumerable<string> roles, string permission)
    {
        throw new NotImplementedException("todo ");
    }
}
