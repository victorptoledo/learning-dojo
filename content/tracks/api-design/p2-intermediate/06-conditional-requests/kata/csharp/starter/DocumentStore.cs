namespace Dojo;

/// <summary>
/// The documents, in memory. Written for you. Seeded with "readme", "changelog" and "license"
/// (version 1, updated 2026-04-01T12:00:00Z). Every change raises the version by one and moves
/// UpdatedAt forward by at least a second.
/// </summary>
public sealed class DocumentStore
{
    private readonly Lock gate = new();
    private readonly Dictionary<string, Document> documents = [];
    private int nextId = 1;

    public DocumentStore()
    {
        var seeded = new DateTimeOffset(2026, 4, 1, 12, 0, 0, TimeSpan.Zero);
        foreach (var id in new[] { "readme", "changelog", "license" })
        {
            documents[id] = new Document(id, id.ToUpperInvariant(), $"The {id}.", 1, seeded);
        }
    }

    public Document Get(string id)
    {
        lock (gate)
        {
            return documents.GetValueOrDefault(id) ?? throw new DocumentNotFoundException(id);
        }
    }

    public Document Create(string title, string body)
    {
        lock (gate)
        {
            var id = $"doc-{nextId++}";
            return documents[id] = new Document(id, title, body, 1, Now());
        }
    }

    /// <summary>Changes the document, unless it is no longer the one you read.</summary>
    public Document Replace(Document read, string title, string body)
    {
        lock (gate)
        {
            Check(read);
            var soonest = read.UpdatedAt.AddSeconds(1);
            var updatedAt = Now() > soonest ? Now() : soonest;
            return documents[read.Id] = new Document(read.Id, title, body, read.Version + 1, updatedAt);
        }
    }

    /// <summary>Deletes the document, unless it is no longer the one you read.</summary>
    public void Delete(Document read)
    {
        lock (gate)
        {
            Check(read);
            documents.Remove(read.Id);
        }
    }

    private void Check(Document read)
    {
        if (Get(read.Id).Version != read.Version)
        {
            throw new PreconditionFailedException(read.Id);
        }
    }

    private static DateTimeOffset Now() =>
        DateTimeOffset.FromUnixTimeSeconds(DateTimeOffset.UtcNow.ToUnixTimeSeconds());
}
