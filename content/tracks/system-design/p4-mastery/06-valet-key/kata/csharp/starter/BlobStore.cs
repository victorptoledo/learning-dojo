namespace Dojo;

/// <summary>Object storage, as the claim check sees it.</summary>
public interface IBlobStore
{
    void Put(string id, byte[] data);

    byte[]? Get(string id);
}

/// <summary>A blob store in memory that counts its writes.</summary>
public sealed class InMemoryBlobStore : IBlobStore
{
    private readonly Dictionary<string, byte[]> blobs = [];

    public int Puts { get; private set; }

    public void Put(string id, byte[] data)
    {
        Puts++;
        blobs[id] = [.. data];
    }

    public byte[]? Get(string id) => blobs.TryGetValue(id, out var data) ? [.. data] : null;

    /// <summary>For tests: replaces a stored blob behind the claim check's back.</summary>
    public void Tamper(string id, byte[] data) => blobs[id] = [.. data];
}
