using System.Diagnostics.CodeAnalysis;
using System.Text.RegularExpressions;

namespace Dojo;

public static partial class Email
{
    public static bool IsValid([NotNullWhen(true)] string? text) => text is not null && Address().IsMatch(text);

    [GeneratedRegex(@"^[^@\s]+@[^@\s]+\.[^@\s]+$")]
    private static partial Regex Address();
}
