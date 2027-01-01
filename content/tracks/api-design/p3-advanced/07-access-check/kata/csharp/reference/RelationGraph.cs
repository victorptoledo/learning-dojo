namespace Dojo;

/// <summary>
/// Zanzibar-style relation tuples "object#relation@subject", where a subject is a user ("user:ana")
/// or a userset ("group:eng#member"), and a fixed schema: editor = direct editors + owners; viewer =
/// direct viewers + editors + viewers of each parent.
/// </summary>
public sealed class RelationGraph
{
    private readonly Dictionary<(string Object, string Relation), HashSet<string>> subjects = [];

    public void Write(string @object, string relation, string subject)
    {
        if (!subjects.TryGetValue((@object, relation), out var known))
        {
            subjects[(@object, relation)] = known = [];
        }

        known.Add(subject);
    }

    public void Delete(string @object, string relation, string subject)
    {
        subjects.GetValueOrDefault((@object, relation))?.Remove(subject);
    }

    /// <summary>True if the user has the relation on the object.</summary>
    public bool Check(string @object, string relation, string user)
    {
        return Check((@object, relation), user, []);
    }

    private bool Check((string Object, string Relation) userset, string user, HashSet<(string, string)> visited)
    {
        if (!visited.Add(userset))
        {
            return false;
        }

        var direct = subjects.GetValueOrDefault(userset) ?? [];
        return direct.Contains(user)
            || direct.Where(subject => subject.Contains('#'))
                .Select(subject => subject.Split('#', 2))
                .Select(parts => (parts[0], parts[1]))
                .Concat(Rewrites(userset.Object, userset.Relation))
                .Any(source => Check(source, user, visited));
    }

    /// <summary>The usersets that have this relation because of the schema.</summary>
    private IEnumerable<(string, string)> Rewrites(string @object, string relation) => relation switch
    {
        "editor" => [(@object, "owner")],
        "viewer" =>
        [
            (@object, "editor"),
            .. (subjects.GetValueOrDefault((@object, "parent")) ?? []).Select(parent => (parent, "viewer")),
        ],
        _ => [],
    };
}
