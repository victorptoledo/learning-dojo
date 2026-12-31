namespace Dojo;

/// <summary>Status, headers and body ("" when there is none).</summary>
public sealed record Response(int Status, string Body = "", params (string Name, string Value)[] Headers)
{
    public bool Equals(Response? other) =>
        other is not null && Status == other.Status && Body == other.Body && Headers.Order().SequenceEqual(other.Headers.Order());

    public override int GetHashCode() => HashCode.Combine(Status, Body, Headers.Length);

    public override string ToString() => $"{Status} [{string.Join(", ", Headers.Order())}] {Body}";
}
