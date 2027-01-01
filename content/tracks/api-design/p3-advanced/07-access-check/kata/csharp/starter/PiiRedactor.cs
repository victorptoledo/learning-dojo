namespace Dojo;

/// <summary>Masks personal data for callers without the pii:read scope; never changes its input.</summary>
public static class PiiRedactor
{
    public static OrderedDictionary<string, object?> Redact(
        OrderedDictionary<string, object?> record,
        IReadOnlyDictionary<string, PiiKind> classification,
        IReadOnlySet<string> scopes)
    {
        throw new NotImplementedException("todo ");
    }
}
