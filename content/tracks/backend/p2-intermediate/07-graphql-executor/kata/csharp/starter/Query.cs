namespace Dojo;

/// <summary>One field of a query: <c>alias: name(args) { selection }</c>. Written for you.</summary>
public sealed record Field(string Name, IReadOnlyList<Field> Selection)
{
    private static readonly Dictionary<string, object> NoArgs = [];

    public Field(string name)
        : this(name, [])
    {
    }

    public IReadOnlyDictionary<string, object> Args { get; private init; } = NoArgs;

    public string? Alias { get; private init; }

    /// <summary>The key of this field in the response: its alias, or its name.</summary>
    public string ResponseKey => Alias ?? Name;

    /// <summary>A string is a field with that name.</summary>
    public static implicit operator Field(string name) => new(name);

    /// <summary>The same field with one more argument.</summary>
    public Field With(string argument, object value) =>
        this with { Args = new Dictionary<string, object>(Args) { [argument] = value } };

    /// <summary>The same field under another key in the response.</summary>
    public Field As(string alias) => this with { Alias = alias };
}

/// <summary>A message and the response keys that lead to it.</summary>
public sealed record GraphQLError(string Message, IReadOnlyList<string> Path);

/// <summary>Data is null when the query is invalid.</summary>
public sealed record Result(OrderedDictionary<string, object?>? Data, IReadOnlyList<GraphQLError> Errors);
