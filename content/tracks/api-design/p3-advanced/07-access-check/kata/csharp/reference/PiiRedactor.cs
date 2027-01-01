namespace Dojo;

/// <summary>Masks personal data for callers without the pii:read scope; never changes its input.</summary>
public static class PiiRedactor
{
    public static OrderedDictionary<string, object?> Redact(
        OrderedDictionary<string, object?> record,
        IReadOnlyDictionary<string, PiiKind> classification,
        IReadOnlySet<string> scopes)
    {
        var full = scopes.Contains("pii:read");
        var redacted = new OrderedDictionary<string, object?>();
        foreach (var (field, value) in record)
        {
            if (full || value is null || !classification.TryGetValue(field, out var kind))
            {
                redacted.Add(field, value);
            }
            else if (kind != PiiKind.Secret)
            {
                redacted.Add(field, Mask(kind, $"{value}"));
            }
        }

        return redacted;
    }

    private static string Mask(PiiKind kind, string value)
    {
        var digits = value.Where(char.IsAsciiDigit).ToArray();
        return kind switch
        {
            PiiKind.Email when value.IndexOf('@') > 0 => $"{value[0]}***{value[value.IndexOf('@')..]}",
            PiiKind.Phone when digits.Length >= 4 => $"***{new string(digits[^4..])}",
            PiiKind.Name when value.Trim() is [var first, ..] => $"{first}.",
            _ => "***",
        };
    }
}
