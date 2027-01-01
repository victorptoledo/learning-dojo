namespace Dojo;

/// <summary>A cursor that cannot be decoded, was tampered with, or belongs to another query.</summary>
public sealed class InvalidCursorException(string message) : Exception(message);

public sealed class InvalidParameterException(string parameter, string message) : Exception(message)
{
    public string Parameter => parameter;
}
