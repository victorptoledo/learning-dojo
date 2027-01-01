namespace Dojo;

/// <summary>
/// Zanzibar-style relation tuples "object#relation@subject", where a subject is a user ("user:ana")
/// or a userset ("group:eng#member"), and a fixed schema: editor = direct editors + owners; viewer =
/// direct viewers + editors + viewers of each parent.
/// </summary>
public sealed class RelationGraph
{
    public void Write(string @object, string relation, string subject)
    {
        throw new NotImplementedException("todo ");
    }

    public void Delete(string @object, string relation, string subject)
    {
        throw new NotImplementedException("todo ");
    }

    /// <summary>True if the user has the relation on the object.</summary>
    public bool Check(string @object, string relation, string user)
    {
        throw new NotImplementedException("todo ");
    }
}
