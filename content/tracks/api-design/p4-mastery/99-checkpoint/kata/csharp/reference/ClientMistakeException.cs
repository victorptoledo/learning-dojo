namespace Dojo;

/// <summary>A mistake of the client, with everything its problem says.</summary>
public sealed class ClientMistakeException(int status, string type, string title, string detail) : Exception(detail)
{
    public int Status { get; } = status;

    public string Type { get; } = type;

    public string Title { get; } = title;
}
