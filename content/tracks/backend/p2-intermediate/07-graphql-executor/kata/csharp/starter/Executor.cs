namespace Dojo;

/// <summary>Validates and executes queries against the schema in the README, batching every level.</summary>
public sealed class Executor(IStore store, int maxDepth)
{
    private readonly IStore store = store;
    private readonly int maxDepth = maxDepth;

    /// <summary>The data and the field errors, or only errors when the query is not valid.</summary>
    public Task<Result> ExecuteAsync(IReadOnlyList<Field> query) =>
        throw new NotImplementedException("todo validate the query, then execute it");
}
